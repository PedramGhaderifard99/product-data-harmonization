-- Data quality queries on the harmonized table "products"
-- (tested with SQLite, see README)

-- 1. How many records and unique articles per country?
SELECT country,
       COUNT(*)                   AS records,
       COUNT(DISTINCT article_no) AS articles
FROM products
GROUP BY country;

-- 2. Duplicates: the same article number more than once in the same country
SELECT country, article_no, COUNT(*) AS count
FROM products
GROUP BY country, article_no
HAVING COUNT(*) > 1;

-- 3. Records without a weight
SELECT country, article_no_original, article_no
FROM products
WHERE weight_kg IS NULL;

-- 4. In how many countries is each article listed?
SELECT article_no, COUNT(DISTINCT country) AS countries
FROM products
GROUP BY article_no
ORDER BY countries DESC, article_no;

-- 5. Revenue per product group (EUR)
SELECT product_group, ROUND(SUM(revenue_eur)) AS revenue_eur
FROM products
GROUP BY product_group
ORDER BY revenue_eur DESC;
