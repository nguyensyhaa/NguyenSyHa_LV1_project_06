import csv
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from bs4 import BeautifulSoup
from tqdm import tqdm
from curl_cffi import requests as curl_requests

INPUT   = "/home/syha456123/glamira_project/data/processed/product_urls.csv"
OUTPUT  = "/home/syha456123/glamira_project/data/processed/product_names.csv"
FAILED  = "/home/syha456123/glamira_project/data/processed/product_failed.csv"

MAX_WORKERS = 2
RETRIES = 3
BROWSERS = ["chrome120", "chrome110", "safari17_0"]
lock = threading.Lock()

# Đọc những product_id đã crawl được rồi
done_ids = set()
with open(OUTPUT, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        done_ids.add(row["product_id"])
print(f"Đã có: {len(done_ids)} product_id")

# Chỉ lấy những cái chưa có
with open(INPUT, encoding="utf-8") as f:
    remaining = [r for r in csv.DictReader(f) if r["product_id"] not in done_ids]
print(f"Còn lại: {len(remaining)} cần crawl")

def get_name(url):
    for attempt in range(1, RETRIES + 1):
        try:
            session = curl_requests.Session()
            res = session.get(url, timeout=10,
                              impersonate=random.choice(BROWSERS), verify=False)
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
            elif res.status_code == 403:
                print(f"[403] retry {attempt}")
            elif res.status_code == 404:
                return None
        except Exception as e:
            print(f"[ERROR] {e}")
        time.sleep(random.uniform(2, 4))
    return None

def crawl(row):
    return row["product_id"], get_name(row["url"]), row["url"]

success, failed = 0, 0

# Append vào file cũ thay vì overwrite
with open(OUTPUT, "a", newline="", encoding="utf-8") as out_f, \
     open(FAILED, "a", newline="", encoding="utf-8") as fail_f:

    out_w  = csv.DictWriter(out_f,  fieldnames=["product_id","product_name","url"])
    fail_w = csv.DictWriter(fail_f, fieldnames=["product_id","url"])

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futures = [ex.submit(crawl, r) for r in remaining]
        for future in tqdm(as_completed(futures), total=len(remaining), desc="Crawling"):
            pid, name, url = future.result()
            with lock:
                if name:
                    out_w.writerow({"product_id": pid, "product_name": name, "url": url})
                    out_f.flush()
                    success += 1
                else:
                    fail_w.writerow({"product_id": pid, "url": url})
                    fail_f.flush()
                    failed += 1

print(f"\n=== XONG ===")
print(f"✅ Thêm được: {success}")
print(f"❌ Thất bại : {failed}")
print(f"📦 Tổng trong file: {len(done_ids) + success}")
