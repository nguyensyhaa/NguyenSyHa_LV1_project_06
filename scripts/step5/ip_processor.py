# Lưu vào MongoDB theo batch stream
print("Lưu vào MongoDB collection ip_locations...")
from pymongo import MongoClient
import csv

client = MongoClient("mongodb://localhost:27017/")
db = client["countly"]
db.ip_locations.drop()

batch = []
total = 0
BATCH = 5000

with open(OUTPUT, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        batch.append(row)
        if len(batch) == BATCH:
            db.ip_locations.insert_many(batch)
            total += len(batch)
            batch = []
            if total % 100000 == 0:
                print(f"  {total:,} docs inserted...")

if batch:
    db.ip_locations.insert_many(batch)
    total += len(batch)

db.ip_locations.create_index("ip", unique=True)
print(f"✓ Xong! {total:,} docs trong ip_locations")


