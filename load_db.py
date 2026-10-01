import csv
import sqlite3

DB_PATH = "books.db"

SCHEMA = """DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS categories;

CREATE TABLE categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    category_name TEXT UNIQUE NOT NULL
);

CREATE TABLE books (
    book_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    price_gbp   REAL NOT NULL,
    price_inr   REAL NOT NULL,
    rating      INTEGER NOT NULL,
    in_stock    INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);
"""
def main():
  with open("clean_books.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

  with sqlite3.connect(DB_PATH) as conn:
    conn.executescript(SCHEMA)
  
  cur = conn.cursor()

  category_ids = {}
  for row in rows:
    if row["category"] not in category_ids:
      cur.execute("INSERT INTO categories (category_name) VALUES (?)", (row["category"],))
      category_ids[row["category"]] = cur.lastrowid
  
  cur.executemany("""
  INSERT INTO books (title, price_gbp, price_inr, rating, in_stock, category_id)
        VALUES (:title, :price_gbp, :price_inr, :rating, :in_stock, :category_id)
        """,(
            {
                "title": row["title"],
                "price_gbp": float(row["price_gbp"]),
                "price_inr": float(row["price_inr"]),
                "rating": int(row["rating"]),
                "in_stock": int(row["in_stock"]),
                "category_id": category_ids[row["category"]],
            }
            for row in rows
        ),  
        )
  conn.commit()

  n_books = cur.execute("SELECT COUNT(*) FROM books").fetchone()[0]
  n_cats = cur.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
  print(f"Loaded {n_books} books across {n_cats} categories into {DB_PATH}")
  
  conn.close()

if __name__ == "__main__":
    main()
  
