import csv
import time
import requests
from bs4 import BeautifulSoup

base = "https://books.toscrape.com/"

# Updated category slugs to match the actual URLs on the website
category_slugs=["travel_2","historical-fiction_4","mystery_3"]

# Corrected the User-Agent string: removed the extra '}'
HEADERS = {"User-Agent":"Mozilla/5.0 (data-pipeline learning exercise)"}

def scrape_category(slug, category_name):
  """walk every painted page of one category, returning a list of row dicts."""
  rows=[]
  # Removed 'index.html' from the initial URL, allowing the server to handle default page serving
  url=f"{base}catalogue/category/books/{slug}/index.html"

  while url:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for pod in soup.select("article.product_pod"):
      title = pod.h3.a["title"].strip()

      price_raw = pod.select_one("p.price_color").get_text(strip=True)

      rating_classes = pod.select_one("p.star-rating")["class"]

      star_rating_text = next(
          (c for c in rating_classes if c != "star-rating"), None
      )

      availability_raw = pod.select_one(
          "p.instock.availability"
      ).get_text(strip=True)

      rows.append(
          {
              "title": title,
              "price_raw": price_raw,
              "star_rating_text": star_rating_text,
              "availability_raw": availability_raw,
              "category" : category_name,
          })
    next_link = soup.select_one("li.next a")

    if next_link:
      url = f"{base}catalogue/category/books/{slug}/" + next_link["href"]
      # Construct the next page URL correctly
      url = f"{base}catalogue/category/books/{slug}/{next_link['href']}"
      time.sleep(0.5)
    else:
      url = None
  
  return rows    

def main():
  all_rows = []
  for slug in category_slugs:
    # The display name needs to be derived from the slug now, or provided separately
    # For simplicity, let's assume we can clean the slug for display, e.g., "travel_2" -> "Travel"
    display_name = slug.split('_')[0].replace("-", " ").title() # Adjusted for new slug format
    print(f"Scraping category : {display_name} ...")
    rows = scrape_category(slug, display_name)
    all_rows.extend(rows)

  print(f"total books scraped : {len(all_rows)}") # Corrected f-string syntax

  with open("raw_books.csv", "w", newline="", encoding="utf-8") as f: # Corrected new_line to newline
    writer = csv.DictWriter(f, fieldnames=["title","price_raw","star_rating_text","availability_raw","category"],)
    writer.writeheader()
    writer.writerows(all_rows)

  print("wrote raw_books.csv")


if __name__ == "__main__":
  main()