# ETL Pipeline สำหรับราคาทองคำ (London Gold Fix)
# ขั้นตอน: อ่าน CSV -> ทำความสะอาด -> บันทึกลง SQLite
import sqlite3
import sys
from pathlib import Path

import pandas as pd

# ให้ import โมดูล _paths จากโฟลเดอร์ data_engineering
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _paths import PROCESSED_DIR, RAW_DIR


def run_etl():
    print("เริ่มกระบวนการ ETL Pipeline (Gold)...")

    csv_path = RAW_DIR / "gold.csv"
    db_path = PROCESSED_DIR / "gold_market.db"

    # --- EXTRACT: ดึงข้อมูลจากไฟล์ CSV ---
    try:
        df = pd.read_csv(csv_path)
        print(f"Extract: โหลดข้อมูลดิบสำเร็จ จำนวน {len(df)} แถว")
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {csv_path}")
        return

    # --- TRANSFORM: แปลงและทำความสะอาด ---
    # แปลงคอลัมน์วันที่เป็นชนิด datetime
    df["Date"] = pd.to_datetime(df["Date"])
    # เปลี่ยนชื่อคอลัมน์เป็น snake_case เพื่อใช้กับ SQL ได้ง่าย
    df.columns = ["date", "usd_am", "usd_pm", "gbp_am", "gbp_pm", "euro_am", "euro_pm"]
    # ลบแถวที่มีค่าว่าง (ส่วนใหญ่เป็นคอลัมน์ราคาช่วง PM)
    df_clean = df.dropna()
    removed = len(df) - len(df_clean)
    print(f"Transform: เหลือข้อมูล {len(df_clean)} แถว (ลบค่าว่าง {removed} แถว)")

    # --- LOAD: บันทึกลงฐานข้อมูล SQLite ---
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    # if_exists='replace' = ถ้ามีตารางเดิมให้เขียนทับ
    df_clean.to_sql("gold_prices", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Load: บันทึกลง {db_path}")
    print("ETL Pipeline เสร็จสมบูรณ์")


if __name__ == "__main__":
    run_etl()
