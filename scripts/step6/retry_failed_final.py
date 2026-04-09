import csv
import time
import random
from pathlib import Path

from bs4 import BeautifulSoup
from curl_cffi import requests as curl_requests

FAILED = Path("/home/syha456123/glamira_project/data/processed/product_failed.csv")
OUTPUT = Path("/home/syha456123/glamira_project/data/processed/product_names.csv")
REMAIN = Path("/home/syha456123/glamira_project/data/processed/product_failed_final.csv")

RETRIES = 3
BROWSERS = ["chrome120", "chrome110", "safari17_0"]

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

def ensure_header(path: Path, fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size == 0:
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=fieldnames).writeheader()

def load_unique_failed(path: Path) -> list[dict]:
    unique = {}
    if not path.exists():
        return []

    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pid = (row.get("product_id") or "").strip()
            url = (row.get("url") or "").strip()
            if pid and url:
                unique[pid] = url  # dedupe theo product_id

    return [{"product_id": pid, "url": url} for pid, url in unique.items()]

def load_done_ids(path: Path) -> set[str]:
    done = set()
    if not path.exists():
        return done

    with path.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pid = (row.get("product_id") or "").strip()
            if pid:
                done.add(pid)
    return done

def get_name(url: str) -> str | None:
    session = curl_requests.Session()
    session.headers.update(HEADERS)

    for attempt in range(1, RETRIES + 1):
        try:
            res = session.get(
                url,
                timeout=10,
                impersonate=random.choice(BROWSERS),
                verify=False,
            )

            if res.status_code == 200:
                soup = BeautifulSoup(res.text, "lxml")

                candidates = [
                    soup.find("h1", class_="product-name"),
                    soup.find("h1", itemprop="name"),
                    soup.find("meta", property="og:title"),
                    soup.find("h1"),
                ]

                for el in candidates:
                    if not el:
                        continue
                    text = el.get("content") or el.get_text(strip=True)
                    if text:
                        return text.split("|")[0].strip()

                print("[EMPTY] Không tìm thấy tên sản phẩm")
                return None

            if res.status_code == 403:
                print(f"[403] attempt {attempt}")

            elif res.status_code == 404:
                print("[404]")
                return None

            else:
                print(f"[HTTP {res.status_code}]")

        except Exception as e:
            print(f"[ERROR] {str(e)[:120]}")

        time.sleep(random.uniform(2, 5))

    return None

def main():
    failed_list = load_unique_failed(FAILED)
    done_ids = load_done_ids(OUTPUT)

    print(f"Retry thực tế (sau clean): {len(failed_list)} URL")
    print(f"Đã có sẵn trong OUTPUT   : {len(done_ids)}")

    ensure_header(OUTPUT, ["product_id", "product_name", "url"])

    success = 0
    still_fail = 0
    skipped = 0

    with OUTPUT.open("a", newline="", encoding="utf-8") as out_f, \
         REMAIN.open("w", newline="", encoding="utf-8") as rem_f:

        out_w = csv.DictWriter(out_f, fieldnames=["product_id", "product_name", "url"])
        rem_w = csv.DictWriter(rem_f, fieldnames=["product_id", "url"])
        rem_w.writeheader()

        for row in failed_list:
            pid = row["product_id"]
            url = row["url"]

            if pid in done_ids:
                skipped += 1
                continue

            print(f"\n👉 Retry: {pid}")
            name = get_name(url)

            if name:
                out_w.writerow({"product_id": pid, "product_name": name, "url": url})
                out_f.flush()
                done_ids.add(pid)
                print(f"[OK] {pid}")
                success += 1
            else:
                rem_w.writerow({"product_id": pid, "url": url})
                rem_f.flush()
                print(f"[FAIL] {pid}")
                still_fail += 1

    print("\n=== RETRY FINAL ===")
    print(f"✅ Cứu được : {success}")
    print(f"❌ Còn fail : {still_fail}")
    print(f"⏭️ Bỏ qua   : {skipped}")
    print(f"📦 Tổng OUTPUT sau retry: {len(done_ids)}")

if __name__ == "__main__":
    main()
