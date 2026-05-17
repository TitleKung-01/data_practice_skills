import pandas as pd
import sqlite3

def run_amazon_etl():
    print("🚀 เริ่มกระบวนการ ETL สำหรับ Amazon Books...")

    # ==========================================
    # 1. EXTRACT: โหลดข้อมูลหนังสือ
    # ==========================================
    try:
        df = pd.read_csv('data/Amazon_BestSelling_Books_500.csv')
        print(f"✅ Extract: โหลดข้อมูลดิบสำเร็จ จำนวน {len(df)} เล่ม")
    except FileNotFoundError:
        print("❌ ไม่พบไฟล์ Amazon_BestSelling_Books_500.csv")
        return

    # ==========================================
    # 2. TRANSFORM: ปรับแต่งให้พร้อมเข้า Database
    # ==========================================
    # 2.1 เปลี่ยนชื่อคอลัมน์ทั้งหมดให้เป็นพิมพ์เล็ก และแทนที่เว้นวรรคด้วย _
    # เช่น "Price (USD)" จะกลายเป็น "price_(usd)" เราจึงต้องเอาวงเล็บออกด้วย
    df.columns = (
        df.columns
        .str.lower()
        .str.replace(' ', '_')
        .str.replace('(', '')
        .str.replace(')', '')
        .str.replace('-', '_')
    )
    
    # ตอนนี้ชื่อคอลัมน์จะเป็น rank, title, price_usd, year_published ฯลฯ

    # 2.2 แปลงข้อมูลตัวเลขบางคอลัมน์จาก Float เป็น Integer
    # เช่น ปี 2024.0 -> 2024, รีวิว 98000.0 -> 98000
    cols_to_int = ['reviews', 'weeks_on_list', 'year_published', 'amazon_bsr']
    for col in cols_to_int:
        df[col] = df[col].astype(int)

    print("✅ Transform: จัดฟอร์แมตชื่อคอลัมน์และประเภทข้อมูลสำเร็จ")

    # ==========================================
    # 3. LOAD: นำเข้าฐานข้อมูล SQLite
    # ==========================================
    conn = sqlite3.connect('clean_data/amazon_data.db')
    
    # บันทึกเป็นตารางชื่อ best_selling_books
    df.to_sql('best_selling_books', conn, if_exists='replace', index=False)
    conn.close()
    
    print("✅ Load: สร้างและบันทึกข้อมูลลงฐานข้อมูล (amazon_data.db) สำเร็จ!")
    print("🎉 ETL Pipeline เสร็จสมบูรณ์")

if __name__ == "__main__":
    run_amazon_etl()