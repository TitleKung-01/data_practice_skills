# ETL Pipeline สำหรับหนังสือขายดีจาก Amazon
# ขั้นตอน: อ่าน CSV -> จัดรูปแบบคอลัมน์ -> บันทึกลง SQLite
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _paths import PROCESSED_DIR, RAW_DIR


def run_amazon_etl():
    print("เริ่มกระบวนการ ETL Pipeline (Amazon Books)...")

    csv_path = RAW_DIR / "Amazon_BestSelling_Books_500.csv"
    db_path = PROCESSED_DIR / "amazon_data.db"

    # --- EXTRACT ---
    try:
        df = pd.read_csv(csv_path)
        print(f"Extract: โหลดข้อมูลดิบสำเร็จ จำนวน {len(df)} เล่ม")
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {csv_path}")
        return

    # --- TRANSFORM ---
    # ทำชื่อคอลัมน์เป็นตัวพิมพ์เล็กและใช้ _ แทนช่องว่าง/อักขระพิเศษ
    df.columns = (
        df.columns.str.lower()
        .str.replace(" ", "_")
        .str.replace("(", "")
        .str.replace(")", "")
        .str.replace("-", "_")
    )

    # แปลงคอลัมน์ตัวเลขให้เป็น int (เดิมอาจเป็น float เช่น 2024.0)
    cols_to_int = ["reviews", "weeks_on_list", "year_published", "amazon_bsr"]
    for col in cols_to_int:
        df[col] = df[col].astype(int)

    print("Transform: จัดฟอร์แมตชื่อคอลัมน์และประเภทข้อมูลสำเร็จ")

    # --- LOAD ---
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    df.to_sql("best_selling_books", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Load: บันทึกลง {db_path}")
    print("ETL Pipeline เสร็จสมบูรณ์")


if __name__ == "__main__":
    run_amazon_etl()
