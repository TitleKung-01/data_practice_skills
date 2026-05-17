# กำหนด path กลางสำหรับโฟลเดอร์ Data Engineering ทั้งโปรเจกต์
from pathlib import Path

# โฟลเดอร์หลักของ data_engineering
DE_ROOT = Path(__file__).resolve().parent
# เก็บไฟล์ข้อมูลดิบ (CSV)
RAW_DIR = DE_ROOT / "raw"
# เก็บฐานข้อมูลหลัง ETL (SQLite .db)
PROCESSED_DIR = DE_ROOT / "processed"
