
import pandas as pd
import numpy as np
from faker import Faker
import random
import os

fake = Faker("en_IN")

# Reproducible data
random.seed(42)
np.random.seed(42)
Faker.seed(42)

# Create data folder
os.makedirs("data", exist_ok=True)

# 1. PRODUCTS DATA
products = []

product_names = [
    "iPhone 15",
    "Samsung Galaxy S24",
    "Dell Laptop",
    "HP Laptop",
    "Nike Shoes",
    "Adidas Shoes",
    "Sony Headphones",
    "Apple Watch",
    "Boat Earbuds",
    "Canon Camera"
]

categories = [
    "Electronics",
    "Fashion",
    "Accessories"
]

for i in range(1, 101):
    products.append({
        "product_id": i,
        "product_name": random.choice(product_names),
        "category": random.choice(categories),
        "price": random.randint(500, 100000),
        "stock": random.randint(0, 200)
    })

products_df = pd.DataFrame(products)
products_df.to_csv("data/products.csv", index=False)


# 2. CUSTOMERS DATA
customers = []

for i in range(1, 501):
    customers.append({
        "customer_id": i,
        "customer_name": fake.name(),
        "email": fake.email(),
        "city": fake.city(),
        "state": fake.state()
    })

customers_df = pd.DataFrame(customers)
customers_df.to_csv("data/customers.csv", index=False)


# 3. ORDERS DATA
orders = []

for i in range(1, 1001):
    product_id = random.randint(1, 100)
    customer_id = random.randint(1, 500)

    orders.append({
        "order_id": i,
        "customer_id": customer_id,
        "product_id": product_id,
        "quantity": random.randint(1, 5),
        "order_amount": random.randint(500, 100000),
        "order_date": fake.date_between(
            start_date="-1y",
            end_date="today"
        ),
        "status": random.choice([
            "Delivered",
            "Shipped",
            "Cancelled",
            "Pending"
        ])
    })

orders_df = pd.DataFrame(orders)
orders_df.to_csv("data/orders.csv", index=False)


print("E-commerce Dataset Created Successfully!")

print("Products:", len(products_df))
print("Customers:", len(customers_df))
print("Orders:", len(orders_df))
