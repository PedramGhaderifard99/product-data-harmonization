"""
Product data harmonization (practice project)

Loads product data from three countries (DE, FR, US), cleans and
standardizes it, and writes the result as CSV and Excel.

Run:  python etl.py
"""
import pandas as pd

USD_TO_EUR = 0.92          # fixed rate, for this exercise only
LB_TO_KG = 0.4536

# Map the French, English and German descriptions to one product group
PRODUCT_GROUPS = {
    "radlagersatz": "Wheel bearing kit", "kit roulement": "Wheel bearing kit", "wheel bearing kit": "Wheel bearing kit",
    "truck hub unit": "Truck hub unit", "moyeu camion": "Truck hub unit",
    "kegelrollenlager": "Tapered roller bearing", "roulement conique": "Tapered roller bearing",
    "dichtring": "Seal", "joint": "Seal", "seal": "Seal",
}
VEHICLES = {"camion": "Truck", "remorque": "Trailer", "truck": "Truck", "trailer": "Trailer", "bus": "Bus"}
UNIT_TO_KG = {"kg": 1, "g": 0.001, "lb": LB_TO_KG}


# ---------- EXTRACT ----------
de = pd.read_csv("data/raw/products_DE.csv", sep=";", decimal=",")
fr = pd.read_csv("data/raw/products_FR.csv", sep=";")
us = pd.read_csv("data/raw/products_US.csv")

# ---------- TRANSFORM ----------
# 1. Same column names for every source
columns = ["article_no_original", "description_original", "weight", "unit", "vehicle", "revenue"]
de.columns = columns
fr.columns = columns
us.columns = columns

de["country"], fr["country"], us["country"] = "DE", "FR", "US"
us["revenue"] = us["revenue"] * USD_TO_EUR          # USD -> EUR

products = pd.concat([de, fr, us], ignore_index=True)

# 2. Standardize article numbers: " vkba 7788 ", "VKBA-7788", "VKBA7788" -> "VKBA 7788"
no = products["article_no_original"].str.strip().str.upper().str.replace(r"[\s-]", "", regex=True)
products["article_no"] = no.str.replace(r"^([A-Z]+)(\d+)$", r"\1 \2", regex=True)

# 3. Weight in kilograms
products["weight_kg"] = (products["weight"] * products["unit"].map(UNIT_TO_KG)).round(1)
products["weight_missing"] = products["weight_kg"].isna().map({True: "Yes", False: "No"})

# 4. Product group, vehicle type, region
products["product_group"] = products["description_original"].str.strip().str.lower().map(PRODUCT_GROUPS)
products["vehicle"] = products["vehicle"].str.strip().str.lower().map(VEHICLES)
products["region"] = products["country"].map({"DE": "Europe", "FR": "Europe", "US": "North America"})

# 5. Flag duplicates (same article number more than once in the same country)
products["duplicate_in_country"] = products.duplicated(["country", "article_no"], keep=False).map({True: "Yes", False: "No"})

products["revenue_eur"] = products["revenue"].round(0)
result = products[["region", "country", "article_no", "article_no_original", "product_group",
                   "description_original", "vehicle", "weight_kg", "weight_missing",
                   "duplicate_in_country", "revenue_eur"]]

# ---------- LOAD ----------
result.to_csv("data/output/products_harmonized.csv", index=False)
result.to_excel("data/output/products_harmonized.xlsx", sheet_name="Products", index=False)

# ---------- Short report ----------
print(f"Records:             {len(result)}")
print(f"Unique articles:     {result['article_no'].nunique()}")
print(f"Missing weights:     {(result['weight_missing'] == 'Yes').sum()}")
print(f"Duplicate rows:      {(result['duplicate_in_country'] == 'Yes').sum()}")
print(f"No product group:    {result['product_group'].isna().sum()}")
