Project 05: Data Collection & Storage Foundation

## Overview
This project sets up the data infrastructure for analyzing Glamira e-commerce behavioral data.
Raw event data (~41M records) is stored in MongoDB, enriched with IP geolocation and product name information.

## Infrastructure
- **VM**: GCP Compute Engine (Debian Linux)
- **Database**: MongoDB 7.x — database: `countly`, collection: `summary`
- **Python**: 3.11

## Project Structure
glamira_project/
├── data/processed/
│   ├── ip_locations.csv       # 3,239,628 IPs with geolocation
│   ├── product_urls.csv       # 19,417 unique product URLs
│   └── product_names.csv      # 17,829 crawled product names
├── scripts/
│   ├── step5/
│   │   └── ip_processor.py    # IP geolocation processing
│   └── step6/
│       ├── collect_urls.py    # Extract product_id + URL from MongoDB
│       └── crawl_names.py     # Crawl product names from Glamira website
├── documentation.md           # Data quality report
└── README.md

## MongoDB Collections
| Collection | Documents | Description |
|---|---|---|
| summary | 41,432,473 | Raw Glamira event data |
| ip_locations | 3,239,628 | IP geolocation data |
| product_names | 17,829 | Crawled product names |

## Step 4: Initial Data Loading
- Imported raw CSV into MongoDB collection `summary`
- 41,432,473 documents across 20 event types
- Created indexes: `ip`, `collection`, `product_id`, `time_stamp`

## Step 5: IP Location Processing
**Script**: `scripts/step5/ip_processor.py`

- Library: `ip2location` 8.11.0 with IP2LOCATION-LITE-DB11.BIN
- Read unique IPs via MongoDB aggregate (avoid 16MB distinct limit)
- Processed 3,239,628 unique IPs → 100% lookup success
- Output: `ip_locations.csv` + MongoDB collection `ip_locations`

**Top countries by IP count:**
| Country | IPs |
|---|---|
| Germany | 362,254 |
| United Kingdom | 238,188 |
| United States | 221,306 |
| France | 201,710 |
| Italy | 171,116 |

## Step 6: Product Name Collection
**Scripts**: `scripts/step6/collect_urls.py` + `scripts/step6/crawl_names.py`

**collect_urls.py** — extracts product_id + URL from 7 collections:
- Group 1: `view_product_detail`, `select_product_option`, `select_product_option_quality`, `add_to_cart_action`, `product_detail_recommendation_visible`, `product_detail_recommendation_noticed` → field: `product_id` + `current_url`
- Group 2: `product_view_all_recommend_clicked` → field: `viewing_product_id` + `referrer_url`
- Result: 19,417 unique product_ids

**crawl_names.py** — crawls active product names:
- Library: `curl_cffi` (bypass 403), `BeautifulSoup`
- Only products returning HTTP 200 = active
- 17,829 / 19,417 success (91.8%)
- Output: `product_names.csv` + MongoDB collection `product_names`

**Top domains crawled:**
| Domain | Products |
|---|---|
| www.glamira.co.uk | 1,899 |
| www.glamira.de | 1,779 |
| www.glamira.fr | 911 |
| www.glamira.com | 745 |
| www.glamira.es | 676 |

## Step 7: Data Quality Verification
| Check | Result |
|---|---|
| Null IP in summary | 0 |
| UNKNOWN in ip_locations | 0 (0%) |
| Null product_name | 0 |
| Duplicate product_id | 0 |
| Crawl success rate | 91.8% |

## Key Findings from Data Exploration
- Field `collection` (not `event_type`) classifies event types
- `product_id` is STRING type in most collections, NUMBER in `checkout.cart_products`
- URLs contain query strings — stripped before crawling
- `distinct("ip")` exceeds MongoDB 16MB limit → must use `aggregate`
- IP2Location BIN file must be unzipped before use
