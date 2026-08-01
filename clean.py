import csv
import statistics

FIXED_RATE = 105.50

RATING_WORDS = {"One": 1,"Two": 2,"Three": 3,"Four": 4,"Five": 5}

def parse_price(price_raw):
  try:
    cleaned = price_raw.encode("ascii","ignore").decode()
    cleaned = cleaned.replace("A"," ").strip()
    cleaned = "".join(ch for ch in cleaned if ch.isdigit() or ch == ".")

    return float(cleaned) if cleaned else None
  except(ValueError,AttributeError):
    return None

def parse_rating(star_rating_text):
  return RATING_WORDS.get(star_rating_text,None)

def parse_availability(availability_raw):
  if not availability_raw:
    return False
  # Fixed: Changed 'text' to 'availability_raw'
  if "in stock" in availability_raw:
    return True
  if "out of stock" in availability_raw:
    return False
  return False

def main():
  with open("raw_books.csv", newline="", encoding="utf-8") as f:
    raw_rows = list(csv.DictReader(f))

  parsed = []
  for row in raw_rows:
    price_gbp = parse_price(row["price_raw"])
    rating = parse_rating(row["star_rating_text"])
    in_stock = parse_availability(row["availability_raw"])
    parsed.append(
        {
        "title" : row["title"],
          "category": row["category"],
          "price_gbp" : price_gbp,
          "rating" : rating,
          "in_stock" : in_stock,
        }
    )

  n_before = len(parsed)
  parsed = [r for r in parsed if r["price_gbp"] is not None]
  n_dropped = n_before - len(parsed)
  if n_dropped:
    print(f"Dropped {n_dropped} row(s) with unparseable price_gbp.")
  good_ratings = [r["rating"] for r in parsed if r["rating"] is not None]
  if good_ratings:
    median_rating = int(round(statistics.median(good_ratings)))
  else:
    median_rating = 3
  n_imputed = 0
  for r in parsed:
    if r["rating"] is None:
      r["rating"] = median_rating
      n_imputed += 1
  if n_imputed:
    print(f"Median-imputed rating ({median_rating}) for {n_imputed} row(s).")

  for r in parsed:
    r["price_inr"] = round(r["price_gbp"] * FIXED_RATE,2)

  with open("clean_books.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "title",
                "category",
                "price_gbp",
                "price_inr",
                "rating",
                "in_stock",
            ],
        )
        writer.writeheader()
        for r in parsed:
            writer.writerow(
                {
                    "title": r["title"],
                    "category": r["category"],
                    "price_gbp": r["price_gbp"],
                    "price_inr": r["price_inr"],
                    "rating": r["rating"],
                    "in_stock": int(r["in_stock"]),
                }
            )
  # Fixed: Moved this print statement inside the main function
  print(f"Wrote clean_books.csv with {len(parsed)} rows.")


if __name__ == "__main__":
    main()