#!/usr/bin/env python3
"""Generate a synthetic e-commerce orders dataset (CSV).

Usage:  python3 generate_data.py [num_rows]      (default 100000)
Output: data/orders.csv

Columns: order_id,customer_id,product,category,price,quantity,order_date,city,payment_method
Prices are in Indian Rupees (INR). Data is synthetic and seeded, so results are reproducible.
"""
import csv
import os
import random
import sys
from datetime import date, timedelta

random.seed(42)

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100000

# (product, category, price)
PRODUCTS = [
    ("Laptop", "Electronics", 52000), ("Smartphone", "Electronics", 18000),
    ("Headphones", "Electronics", 2200), ("Smart Watch", "Electronics", 4500),
    ("Bluetooth Speaker", "Electronics", 2800), ("Power Bank", "Electronics", 1400),
    ("T-Shirt", "Fashion", 599), ("Jeans", "Fashion", 1599), ("Sneakers", "Fashion", 2499),
    ("Jacket", "Fashion", 2999), ("Kurta", "Fashion", 1299),
    ("Mixer Grinder", "Home & Kitchen", 3200), ("Cookware Set", "Home & Kitchen", 2700),
    ("Water Bottle", "Home & Kitchen", 450), ("Bedsheet Set", "Home & Kitchen", 1200),
    ("Novel", "Books", 350), ("Programming Book", "Books", 799), ("Exam Guide", "Books", 450),
    ("Face Wash", "Beauty", 280), ("Perfume", "Beauty", 1500), ("Moisturizer", "Beauty", 520),
    ("Cricket Bat", "Sports", 2100), ("Yoga Mat", "Sports", 899), ("Football", "Sports", 750),
]

# cheaper items sell in larger quantities and more often
WEIGHTS = [max(1.0, 3000.0 / p[2]) ** 0.7 for p in PRODUCTS]

CITIES = ["Bengaluru", "Mumbai", "Delhi", "Hyderabad", "Chennai", "Pune",
          "Kolkata", "Kalaburagi", "Ahmedabad", "Jaipur"]
CITY_W = [14, 15, 15, 11, 10, 9, 8, 3, 8, 7]
PAYMENTS = ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking"]
PAY_W = [40, 15, 15, 22, 8]

START = date(2025, 1, 1)
END = date(2026, 10, 31)
DAYS = (END - START).days + 1
# festive boost in Oct/Nov and a small one in Jan, plus a gentle upward trend
def day_weight(d):
    w = 1.0 + (d - START).days / DAYS
    if d.month in (10, 11):
        w *= 1.8
    if d.month == 1:
        w *= 1.2
    return w
DAY_LIST = [START + timedelta(days=i) for i in range(DAYS)]
DAY_W = [day_weight(d) for d in DAY_LIST]

# 3000 customers; a minority of customers place most orders
NUM_CUST = 3000
CUST = [f"C{1000 + i}" for i in range(NUM_CUST)]
CUST_W = [1.0 / (i + 8) ** 0.6 for i in range(NUM_CUST)]

out_dir = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(out_dir, "orders.csv")
with open(path, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["order_id", "customer_id", "product", "category", "price",
                "quantity", "order_date", "city", "payment_method"])
    prods = random.choices(PRODUCTS, weights=WEIGHTS, k=N)
    custs = random.choices(CUST, weights=CUST_W, k=N)
    days = random.choices(DAY_LIST, weights=DAY_W, k=N)
    cities = random.choices(CITIES, weights=CITY_W, k=N)
    pays = random.choices(PAYMENTS, weights=PAY_W, k=N)
    for i in range(N):
        name, cat, price = prods[i]
        qty = 1 if price > 5000 else random.choices([1, 2, 3, 4], weights=[60, 25, 10, 5])[0]
        # small price variation (discounts / offers)
        p = round(price * random.choice([1.0, 1.0, 1.0, 0.95, 0.9]), 2)
        w.writerow([f"O{100000 + i}", custs[i], name, cat, p, qty,
                    days[i].isoformat(), cities[i], pays[i]])

print(f"Wrote {N} rows to {path}")
