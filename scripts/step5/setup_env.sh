#!/bin/bash
echo "Cài Python packages..."
python3 -m pip install ip2location pymongo --break-system-packages

python3 -c "import IP2Location; print('✓ ip2location OK')"
python3 -c "import pymongo; print('✓ pymongo OK')"

echo ""
echo "Kiểm tra MongoDB..."
python3 - <<'PYEOF'
from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017/")
db = client["countly"]
count = db.summary.estimated_document_count()
ips = len(db.summary.distinct("ip"))
print(f"✓ db.summary: {count:,} docs")
print(f"✓ IP duy nhất: {ips:,}  ← số lần tra cứu thực tế")
PYEOF

echo ""
echo "Hướng dẫn tải file IP2Location:"
echo "  1. Vào https://lite.ip2location.com/database/db11"
echo "  2. Đăng ký miễn phí → tải IP2LOCATION-LITE-DB11.BIN"
echo "  3. Chạy lệnh sau để download thẳng vào VM:"
echo "     wget -O /home/syha456123/glamira_project/ip2location_db/IP2LOCATION-LITE-DB11.BIN 'PASTE_LINK_TAI_XUONG_VAO_DAY'"
