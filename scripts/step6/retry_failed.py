import csv
import time
import random
from bs4 import BeautifulSoup
from curl_cffi import requests as curl_requests

FAILED  = "/home/syha456123/glamira_project/data/processed/product_failed.csv"
OUTPUT  = "/home/syha456123/glamira_project/data/processed/product_names.csv"
REMAIN  = "/home/syha456123/glamira_project/data/processed/product_failed_remain.csv"

RETRIES = 3
BROWSERS = ["chrome120", "chrome110", "safari17_0"]

session = curl_requests.Session()

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-US,en;q=0.9"
}

# ========================
# Load failed list
# ========================
with open(FAILED, encoding="utf-8") as f:
    failed_list = list(csv.DictReader(f))

print(f"Cần retry: {len(failed_list)} URL")

# ========================
# Crawl lại
# ========================
def get_name(url):
    for attempt in range(1, RETRIES + 1):
        try:
            res = session.get(
                url,
                timeout=10,
                headers=HEADERS,
                impersonate=random.choice(BROWSERS),
                verify=False
            )

            if res.status_code == 200:
                soup = BeautifulSoup(res.text, "lxml")

                for el in [
                    soup.find("h1", class_="product-name"),
                    soup.find("h1", itemprop="name"),
                    soup.find("meta", property="og:title"),
                    soup.find("h1"),
                ]:
                    if el:
                        text = el.get("content") or el.get_text(strip=True)
                        if text:
                            return text.split("|")[0].strip()

                print("[EMPTY]")
                return None

            elif res.status_code == 403:
                print(f"[403] attempt {attempt}")

            elif res.status_code == 404:
                print("[404]")
                return None

        except Exception as e:
            print(f"[ERROR] {str(e)[:60]}")

        time.sleep(random.uniform(2, 5))  # 👉 retry chậm hơn

    return None

# ========================
# RUN (single thread cho chắc)
# ========================
success, still_fail = 0, 0

with open(OUTPUT, "a", newline="", encoding="utf-8") as out_f, \
     open(REMAIN, "w", newline="", encoding="utf-8") as rem_f:

    out_w = csv.DictWriter(out_f, fieldnames=["product_id","product_name","url"])
    rem_w = csv.DictWriter(rem_f, fieldnames=["product_id","url"])

    rem_w.writeheader()

    for row in failed_list:
        pid = row["product_id"]
        url = row["url"]

        print(f"\n👉 Retry: {pid}")

        name = get_name(url)

        if name:
            out_w.writerow({"product_id": pid, "product_name": name, "url": url})
            out_f.flush()
            print(f"[OK] {pid}")
            success += 1
        else:
            rem_w.writerow(row)
            rem_f.flush()
            print(f"[FAIL] {pid}")
            still_fail += 1

print("\n=== RETRY XONG ===")
print(f"✅ Cứu được : {success}")
print(f"❌ Còn fail : {still_fail}")

