
import sqlite3
from pathlib import Path

# Database path
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ecommerce.db"

# Connect database
conn = sqlite3.connect(DB_PATH)

# 1. Check products
print("\n--- PRODUCTS ---")

cursor = conn.execute("""
SELECT * FROM products LIMIT 10
""")

for row in cursor.fetchall():
    print(row)


# 2. Calculate total revenue
print("\n--- TOTAL REVENUE ---")

cursor = conn.execute("""
SELECT SUM(order_amount)
FROM orders
WHERE status = 'Delivered'
""")

print("Total Revenue:", cursor.fetchone()[0])


# 3. Top 5 selling products
print("\n--- TOP 5 PRODUCTS ---")

query = """
SELECT
    p.product_name,
    SUM(o.quantity) AS total_sold
FROM orders o
JOIN products p
ON o.product_id = p.product_id
WHERE o.status = 'Delivered'
GROUP BY p.product_id
ORDER BY total_sold DESC
LIMIT 5
"""

cursor = conn.execute(query)

for row in cursor.fetchall():
    print(row)

conn.close()
