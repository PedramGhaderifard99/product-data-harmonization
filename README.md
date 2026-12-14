# Product Data Harmonization

A small data cleaning project with **Python (pandas)** and **SQL**.

The starting point: product data for truck spare parts from three countries (DE, FR, US). Every source has a different structure, and the same article shows up in different spellings. The goal is one consistent table that can be analyzed reliably.

![Before / After](images/before_after.png)

## Problems in the raw data

| Problem | Example |
|---|---|
| Article numbers written differently | `VKBA-2200`, ` vkba 2200 `, `VKBA2200` |
| Weights in different units | kg (DE), g (FR), lb (US) |
| Descriptions in different languages | Radlagersatz, Kit roulement, Wheel bearing kit |
| Different file formats | `;` and decimal comma (DE), `,` and decimal point (US) |
| Revenue in different currencies | EUR (DE, FR), USD (US) |
| Duplicates and missing values | VKBA 5377 twice in DE, two weights missing |

## Approach (ETL)

**Extract:** Read the three CSV files with pandas, each with the right separator and decimal format.

**Transform:**
1. Use the same column names for every source and combine the tables
2. Normalize article numbers (spaces, hyphens, upper/lower case) to the format `VKBA 2200`
3. Convert all weights to kilograms
4. Map the descriptions to one product group with a lookup table
5. Standardize vehicle types (Camion → Truck, Remorque → Trailer)
6. Convert USD to EUR (fixed rate of 0.92, for this exercise only)
7. Flag missing weights and duplicates instead of silently deleting them

**Load:** Save the result as CSV and Excel, then run data quality checks with SQL.

## Result

| Metric | Value |
|---|---|
| Records | 28 |
| Unique articles | 12 |
| Duplicate entry | 1 (VKBA 5377 in DE) |
| Missing weights | 2 (VKBA 1002 in DE, VKBA 2201 in US) |

The SQL queries in [`sql/data_quality.sql`](sql/data_quality.sql) find duplicates with `GROUP BY` and `HAVING`, missing values with `IS NULL`, and show in how many countries each article is listed.

## Project structure

```
├── etl.py                 # Python ETL: load, clean, save
├── run_sql.py             # loads the result into SQLite and runs the SQL queries
├── sql/data_quality.sql   # data quality queries
├── data/raw/              # raw data from DE, FR, US
└── data/output/           # harmonized table (CSV, Excel)
```

## How to run

```bash
pip install -r requirements.txt
python etl.py
python run_sql.py
```

## What I learned

Most of the work is not in the visualization, it is in making the data comparable. I prefer to flag missing or duplicate values instead of just deleting them, so the business side can decide which value is correct.

Next step: a data quality dashboard based on the harmonized table.

*All data in this project is fictional sample data.*
