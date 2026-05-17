import pandas as pd
import sqlite3

def run_etl():
    print("🚀 เริ่มกระบวนการ ETL Pipeline...")

    # ==========================================
    # 1. EXTRACT: ดึงข้อมูลจากไฟล์ CSV
    # ==========================================
    try:
        df = pd.read_csv('data/gold.csv')
        print(f"✅ Extract: โหลดข้อมูลดิบสำเร็จ จำนวน {len(df)} แถว")
    except FileNotFoundError:
        print("❌ ไม่พบไฟล์ gold.csv โปรดตรวจสอบให้แน่ใจว่าไฟล์อยู่ในโฟลเดอร์เดียวกัน")
        return

    # ==========================================
    # 2. TRANSFORM: ทำความสะอาดและจัดรูปแบบข้อมูล
    # ==========================================
    # 2.1 แปลงคอลัมน์ Date เป็นชนิดข้อมูล Datetime
    df['Date'] = pd.to_datetime(df['Date'])

    # 2.2 เปลี่ยนชื่อคอลัมน์ให้ไม่มีช่องว่างและวงเล็บ (ง่ายต่อการเขียน SQL)
    df.columns = ['date', 'usd_am', 'usd_pm', 'gbp_am', 'gbp_pm', 'euro_am', 'euro_pm']

    # 2.3 จัดการ Missing Values (พบว่ามีค่าว่าง 36 แถวในคอลัมน์ PM)
    # เราจะเลือกลบแถวที่มีข้อมูลไม่ครบออก
    df_clean = df.dropna()
    print(f"✅ Transform: ทำความสะอาดข้อมูลสำเร็จ เหลือข้อมูล {len(df_clean)} แถว (ลบค่าว่างออกไป {len(df) - len(df_clean)} แถว)")

    # ==========================================
    # 3. LOAD: นำเข้าฐานข้อมูล
    # ==========================================
    # สร้างการเชื่อมต่อกับฐานข้อมูล SQLite (หากไม่มีไฟล์นี้ ระบบจะสร้างให้ใหม่)
    conn = sqlite3.connect('gold_market.db')
    
    # บันทึก DataFrame ลงในตารางชื่อ 'gold_prices'
    # if_exists='replace' หมายถึง ถ้ามีตารางนี้อยู่แล้วให้เขียนทับเลย
    df_clean.to_sql('gold_prices', conn, if_exists='replace', index=False)
    
    # ปิดการเชื่อมต่อ Database
    conn.close()
    print("✅ Load: บันทึกข้อมูลลงฐานข้อมูล SQLite (gold_market.db) สำเร็จ!")
    print("🎉 ETL Pipeline ทำงานเสร็จสมบูรณ์")

# สั่งให้ฟังก์ชันทำงาน
if __name__ == "__main__":
    run_etl()