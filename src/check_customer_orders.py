
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "database" / "ecommerce.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

for table in ["customers", "orders"]:

    print(f"\n========== {table.upper()} TABLE ==========")

    cursor.execute(f"PRAGMA table_info({table})")

    columns = cursor.fetchall()

    for column in columns:
        print("Column:", column[1], "| Type:", column[2])

    print("\nSample Records:")

    cursor.execute(f"SELECT * FROM {table} LIMIT 5")

    for row in cursor.fetchall():
        print(row)

conn.close()
