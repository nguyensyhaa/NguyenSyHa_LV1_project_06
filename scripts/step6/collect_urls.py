from pymongo import MongoClient
import csv

client = MongoClient("mongodb://localhost:27017/")
db = client["countly"]

OUTPUT = "/home/syha456123/glamira_project/data/processed/product_urls.csv"

GROUP1 = [
    "view_product_detail",
    "select_product_option",
    "select_product_option_quality",
    "add_to_cart_action",
    "product_detail_recommendation_visible",
    "product_detail_recommendation_noticed",
]

product_url_map = {}

print("Nhóm 1: 6 collections...")
for col_name in GROUP1:
    cursor = db.summary.find(
        {"collection": col_name},
        {"product_id": 1, "viewing_product_id": 1, "current_url": 1, "_id": 0}
    )
    count = 0
    for doc in cursor:
        pid = doc.get("product_id") or doc.get("viewing_product_id")
        url = doc.get("current_url", "")
        if pid and url and pid not in product_url_map:
            product_url_map[pid] = url.split("?")[0]
            count += 1
    print(f"  {col_name}: +{count} | tổng: {len(product_url_map)}")

print("Nhóm 2: product_view_all_recommend_clicked...")
cursor2 = db.summary.find(
    {"collection": "product_view_all_recommend_clicked"},
    {"viewing_product_id": 1, "referrer_url": 1, "_id": 0}
)
count2 = 0
for doc in cursor2:
    pid = doc.get("viewing_product_id")
    url = doc.get("referrer_url", "")
    if pid and url and pid not in product_url_map:
        product_url_map[pid] = url.split("?")[0]
        count2 += 1
print(f"  +{count2} | tổng: {len(product_url_map)}")

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["product_id", "url"])
    writer.writeheader()
    for pid, url in product_url_map.items():
        writer.writerow({"product_id": pid, "url": url})

print(f"✓ Xong! {len(product_url_map)} sản phẩm → {OUTPUT}")
