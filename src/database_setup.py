
import pandas as pd
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "database"

DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "ecommerce.db"

# 1. Load CSV files
products = pd.read_csv(DATA_DIR / "products.csv")
customers = pd.read_csv(DATA_DIR / "customers.csv")
orders = pd.read_csv(DATA_DIR / "orders.csv")

print("CSV files loaded successfully!")

# 2. Remove duplicate records
products = products.drop_duplicates(subset=["product_id"])
customers = customers.drop_duplicates(subset=["customer_id"])
orders = orders.drop_duplicates(subset=["order_id"])

# 3. Handle missing values
products = products.dropna()
customers = customers.dropna()

orders = orders.dropna(
    subset=[
        "order_id",
        "customer_id",
        "product_id",
        "quantity",
        "order_date"
    ]
)

# 4. Correct data types
products["product_id"] = products["product_id"].astype(int)
customers["customer_id"] = customers["customer_id"].astype(int)
orders["order_id"] = orders["order_id"].astype(int)

products["price"] = pd.to_numeric(products["price"])
products["stock"] = pd.to_numeric(products["stock"])
orders["quantity"] = pd.to_numeric(orders["quantity"])

# 5. Validate relationships
orders = orders[
    orders["customer_id"].isin(customers["customer_id"])
    & orders["product_id"].isin(products["product_id"])
]

# 6. Calculate realistic order amounts
orders = orders.merge(
    products[["product_id", "price"]],
    on="product_id",
    how="left"
)

orders["order_amount"] = (
    orders["price"] * orders["quantity"]
)

orders = orders.drop(columns=["price"])

# Format dates
orders["order_date"] = pd.to_datetime(
    orders["order_date"]
).dt.strftime("%Y-%m-%d")

print("Data cleaning completed!")

# 7. Connect to SQLite
conn = sqlite3.connect(DB_PATH)

# Enable foreign key checking
conn.execute("PRAGMA foreign_keys = ON")

# 8. Create database tables
conn.executescript("""
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    customer_name TEXT,
    email TEXT,
    city TEXT,
    state TEXT
);

CREATE TABLE orders (
    order_id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    order_amount REAL,
    order_date TEXT,
    status TEXT,
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),
    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);
""")

# 9. Store data in SQLite
products.to_sql(
    "products", conn,
    if_exists="append", index=False
)

customers.to_sql(
    "customers", conn,
    if_exists="append", index=False
)

orders.to_sql(
    "orders", conn,
    if_exists="append", index=False
)

# 10. Verify database
print("\nDATABASE CREATED SUCCESSFULLY!")

for table in ["products", "customers", "orders"]:
    count = pd.read_sql_query(
        f"SELECT COUNT(*) AS total FROM {table}",
        conn
    )
    print(table, ":", count.iloc[0]["total"])

conn.close()

print("\nDatabase location:", DB_PATH)
