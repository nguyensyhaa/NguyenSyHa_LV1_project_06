	cat > /home/syha456123/glamira_project/documentation.md << 'EOF'
# Project 05 — Data Collection & Storage Foundation
## Documentation & Testing Report

### Môi trường
- VM: uni-gap (Debian Linux)
- User: syha456123
- MongoDB: 7.x (localhost:27017)
- Database: countly
- Python: 3.11

### Cấu trúc thư mục
glamira_project/
├── data/processed/
│   ├── ip_locations.csv       (183MB, 3,239,628 dòng)
│   └── product_names.csv      (17,829 dòng)
├── scripts/
│   ├── step5/ip_processor.py
│   └── step6/
│       ├── collect_urls.py
│       └── crawl_names.py
└── ip2location_db/
    └── IP2LOCATION-LITE-DB11.BIN (91MB)

### Collections trong MongoDB (db: countly)
| Collection    | Số docs    | Mô tả                          |
|---------------|------------|--------------------------------|
| summary       | 41,432,473 | Raw data từ Glamira            |
| ip_locations  | 3,239,628  | IP geolocation                 |
| product_names | 17,829     | Tên sản phẩm crawl từ website  |

### Step 4: Data Loading
- Collection: summary
- Field phân loại: collection (20 loại event)
- Indexes: ip, collection, product_id, time_stamp, device_id
- Khoảng thời gian: 2020-06

### Step 5: IP Location Processing
- Thư viện: ip2location 8.11.0
- Database: IP2LOCATION-LITE-DB11.BIN (DB11 Lite)
- Tổng IP duy nhất: 3,239,628
- Tra được: 3,239,628 (100%)
- Top quốc gia: Germany (362,254), UK (238,188), USA (221,306), France (201,710), Italy (171,116)

### Step 6: Product Name Collection
- Tổng product_id duy nhất: 19,417
- Crawl thành công: 17,829 (91.8%)
- Thất bại: 1,588 (8.2%) — URL 404 hoặc timeout
- Top domain: glamira.co.uk (1,899), glamira.de (1,779), glamira.fr (911)
- Thư viện: curl_cffi (bypass 403), BeautifulSoup

### Step 7: Data Quality Verification
| Kiểm tra                        | Kết quả |
|---------------------------------|---------|
| IP rỗng/null trong summary      | 0       |
| IP UNKNOWN trong ip_locations   | 0 (0%)  |
| Tên sản phẩm rỗng/null          | 0       |
| product_id trùng lặp            | 0       |

### Deliverables
- [x] Working VM với MongoDB
- [x] Python script IP processing (ip_processor.py)
- [x] Python scripts product name (collect_urls.py, crawl_names.py)
- [x] ip_locations.csv (183MB, 3,239,628 dòng)
- [x] product_names.csv (17,829 sản phẩm)
- [x] Documentation (file này)
EOF
