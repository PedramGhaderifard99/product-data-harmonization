"""Loads the result into an SQLite database and runs sql/data_quality.sql.

Run (after etl.py):  python run_sql.py
"""
import sqlite3
import pandas as pd

df = pd.read_csv("data/output/products_harmonized.csv")
con = sqlite3.connect(":memory:")
df.to_sql("products", con, index=False)

with open("sql/data_quality.sql", encoding="utf-8") as f:
    queries = [q.strip() for q in f.read().split(";") if "SELECT" in q]

for q in queries:
    title = [line for line in q.splitlines() if line.startswith("--")][-1]
    sql = "\n".join(line for line in q.splitlines() if not line.startswith("--"))
    print("\n" + title)
    print(pd.read_sql(sql, con).to_string(index=False))
