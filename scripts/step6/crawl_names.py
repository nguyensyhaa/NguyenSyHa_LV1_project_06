
import csv
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from bs4 import BeautifulSoup
from tqdm import tqdm
from curl_cffi import requests as curl_requests

# ================= CONFIG =================
INPUT  = "/home/syha456123/glamira_project/data/processed/product_urls.csv"
OUTPUT = "/home/syha456123/glamira_project/data/processed/product_names.csv"
FAILED = "/home/syha456123/glamira_project/data/processed/product_failed.csv"

MAX_WORKERS = 2
RETRIES = 3

BROWSERS = ["chrome120", "chrome110", "safari17_0"]

lock = threading.Lock()

# ================= CORE =================
def get_name(url):
    for attempt in range(1, RETRIES + 1):
        try:
            session = curl_requests.Session()

            res = session.get(
                url,
                timeout=10,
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

            elif res.status_code == 403:
                print(f"[403] retry {attempt}")

            elif res.status_code == 404:
                return None

        except Exception as e:
            print(f"[ERROR] {e}")

        # delay nhẹ để tránh bị block
        time.sleep(random.uniform(2, 4))

    return None


def crawl(row):
    pid = row["product_id"]
    url = row["url"]
    name = get_name(url)
    return pid, name, url


# ================= LOAD =================
with open(INPUT, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

print(f"\n🚀 Crawl {len(rows)} URLs với {MAX_WORKERS} threads\n")

# ================= RUN =================
results = []
failed = []

with open(OUTPUT, "w", newline="", encoding="utf-8") as out_f, \
     open(FAILED, "w", newline="", encoding="utf-8") as fail_f:

    out_w  = csv.DictWriter(out_f,  fieldnames=["product_id","product_name","url"])
    fail_w = csv.DictWriter(fail_f, fieldnames=["product_id","url"])

    out_w.writeheader()
    fail_w.writeheader()

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futures = [ex.submit(crawl, r) for r in rows]

        for future in tqdm(as_completed(futures), total=len(rows), desc="Crawling"):
            pid, name, url = future.result()

            with lock:
                if name:
                    out_w.writerow({
                        "product_id": pid,
                        "product_name": name,
                        "url": url
                    })
                    results.append(pid)
                else:
                    fail_w.writerow({
                        "product_id": pid,
                        "url": url
                    })
                    failed.append(pid)

# ================= DONE =================
print("\n=== DONE ===")
print(f"✅ Success: {len(results)}")
print(f"❌ Failed : {len(failed)}")

