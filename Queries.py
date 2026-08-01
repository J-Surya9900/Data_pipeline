"""
queries.py
----------
Runs >= 5 SQL queries against books.db covering SELECT/WHERE, ORDER BY,
LIMIT, DISTINCT, IN/BETWEEN, and a JOIN across the two tables. Prints each
query + its output, logs everything to query_results.txt, then reads two
of the results back into pandas via pd.read_sql, and reproduces the join
query's result with pd.merge on in-memory DataFrames (no SQL) to show the
two approaches agree.

Usage:
    python queries.py
"""

import sqlite3
import pandas as pd

DB_PATH = "books.db"


def run_and_log(cur, log, label, sql):
    log.append(f"\n--- {label} ---")
    log.append(sql.strip())
    rows = cur.execute(sql).fetchall()
    cols = [d[0] for d in cur.description]
    log.append(" | ".join(cols))
    for row in rows:
        log.append(" | ".join(str(v) for v in row))
    log.append(f"({len(rows)} rows)")
    return rows, cols


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    log = []

    # 1. SELECT / WHERE
    q1 = """
    SELECT title, price_gbp, rating
    FROM books
    WHERE in_stock = 1;
    """
    run_and_log(cur, log, "Q1: SELECT/WHERE - in-stock books", q1)

    # 2. ORDER BY + LIMIT
    q2 = """
    SELECT title, price_gbp
    FROM books
    ORDER BY price_gbp DESC
    LIMIT 10;
    """
    run_and_log(cur, log, "Q2: ORDER BY/LIMIT - 10 most expensive books", q2)

    # 3. DISTINCT
    q3 = """
    SELECT DISTINCT category_name
    FROM categories;
    """
    run_and_log(cur, log, "Q3: DISTINCT - category list", q3)

    # 4. IN / BETWEEN
    q4 = """
    SELECT title, price_gbp, rating
    FROM books
    WHERE rating IN (4, 5)
      AND price_gbp BETWEEN 10 AND 40;
    """
    run_and_log(cur, log, "Q4: IN/BETWEEN - highly-rated mid-price books", q4)

    # 5. JOIN - top-rated books per category (top 10 overall by rating/price, joined)
    q5 = """
    SELECT c.category_name, b.title, b.rating, b.price_gbp, b.price_inr
    FROM books b
    JOIN categories c ON b.category_id = c.category_id
    ORDER BY c.category_name, b.rating DESC, b.price_gbp DESC
    LIMIT 10;
    """
    join_rows, join_cols = run_and_log(
        cur, log, "Q5: JOIN - books with category names (top 10)", q5
    )

    with open("query_results.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print("\n".join(log))
    print("\nWrote query_results.txt")

    # --- pandas comparison ---
    print("\n=== pandas read_sql for Q1 and Q3 ===")
    df_q1 = pd.read_sql(q1, conn)
    df_q3 = pd.read_sql(q3, conn)
    print("\nQ1 via pd.read_sql:\n", df_q1.head())
    print("\nQ3 via pd.read_sql:\n", df_q3)

    print("\n=== Reproducing the JOIN (Q5) via pd.merge, no SQL ===")
    books_df = pd.read_sql("SELECT * FROM books", conn)
    categories_df = pd.read_sql("SELECT * FROM categories", conn)

    merged_df = books_df.merge(categories_df, on="category_id", how="inner")
    merged_df = merged_df.sort_values(
        ["category_name", "rating", "price_gbp"], ascending=[True, False, False]
    ).head(10)[["category_name", "title", "rating", "price_gbp", "price_inr"]]

    sql_join_df = pd.DataFrame(join_rows, columns=join_cols)

    print("\nSQL JOIN result (pd.read_sql of Q5):\n", sql_join_df.reset_index(drop=True))
    print("\npd.merge result (in-memory, no SQL):\n", merged_df.reset_index(drop=True))

    match = sql_join_df.reset_index(drop=True).equals(merged_df.reset_index(drop=True))
    print(f"\nSQL JOIN output matches pd.merge output: {match}")

    conn.close()


if __name__ == "__main__":
    main()
