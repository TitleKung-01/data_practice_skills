# Data Practice Skill

**A comprehensive data practice project featuring end-to-end pipelines: Data Engineering (ETL), Exploratory Data Analysis, and Data Science experiments using Gold Market, Amazon, and Netflix datasets.**

โปรเจกต์ฝึกงานด้านข้อมูล แบ่งงานเป็น 3 ส่วนหลัก: **Data Engineering** (ETL), **Data Analysis** (กราฟ/รายงาน), และ **Data Science** (โมเดลพื้นฐาน)

---

## โครงสร้างโปรเจกต์

```
data_practice_skills/
├── data_engineering/          # ดึง ทำความสะอาด โหลดข้อมูล (ETL)
│   ├── raw/                   # ไฟล์ CSV ต้นทาง
│   ├── processed/             # ฐานข้อมูล SQLite หลัง ETL
│   ├── pipelines/
│   │   ├── etl_pipeline_gold.py
│   │   ├── etl_pipeline_booksell.py
│   │   └── etl_pipeline_netflix.py
│   └── requirements.txt
│
├── data_analysis/             # วิเคราะห์และสร้างกราฟ
│   ├── gold_analysis.py
│   ├── netflix_analysis.py
│   └── outputs/
│       ├── charts/            # กราฟ PNG (gold/, netflix/)
│       └── reports/           # รายงานสรุป .txt
│
├── data_science/              # ทดลองโมเดล / ML
│   ├── experiments/
│   │   └── gold_price_forecast.py
│   ├── notebooks/             # สำหรับ Jupyter (ถ้ามี)
│   └── outputs/
│
└── requirements.txt           # ติดตั้ง dependencies ทั้งโปรเจกต์
```

---

## ชุดข้อมูล

| ไฟล์ดิบ | Pipeline | ฐานข้อมูลหลัง ETL | ตาราง |
|---------|----------|-------------------|--------|
| `gold.csv` | `etl_pipeline_gold.py` | `gold_market.db` | `gold_prices` |
| `Amazon_BestSelling_Books_500.csv` | `etl_pipeline_booksell.py` | `amazon_data.db` | `best_selling_books` |
| `netflix_titles.csv` | `etl_pipeline_netflix.py` | `netflix_data.db` | `netflix_titles` |

---

## ความต้องการของระบบ

- Python 3.10 ขึ้นไป (ทดสอบบน 3.13)
- pip

---

## การติดตั้ง

เปิด Terminal ที่โฟลเดอร์โปรเจกต์ แล้วรัน:

```powershell
pip install -r requirements.txt
```

ติดตั้งเฉพาะส่วนใดส่วนหนึ่งได้ เช่น:

```powershell
pip install -r data_engineering/requirements.txt
pip install -r data_analysis/requirements.txt
pip install -r data_science/requirements.txt
```

---

## วิธีใช้งาน

### ลำดับที่แนะนำ

1. รัน **ETL** ก่อน (สร้าง/อัปเดต `.db` ใน `processed/`)
2. รัน **Analysis** (สร้างกราฟและรายงาน)
3. รัน **Data Science** (ถ้าต้องการทดลองโมเดล)

### 1) Data Engineering — ETL

```powershell
# ราคาทองคำ (London Fix)
python data_engineering/pipelines/etl_pipeline_gold.py

# หนังสือขายดี Amazon
python data_engineering/pipelines/etl_pipeline_booksell.py

# คลังคอนเทนต์ Netflix
python data_engineering/pipelines/etl_pipeline_netflix.py
```

**สิ่งที่ ETL ทำ (ตัวอย่าง Netflix):**
- แปลงชื่อคอลัมน์เป็น `snake_case`
- แปลงวันที่ `date_added` เป็น datetime
- แยก `duration` เป็น `duration_amount` + `duration_unit`
- บันทึกลง SQLite

### 2) Data Analysis — กราฟและรายงาน

```powershell
# วิเคราะห์ราคาทอง
python data_analysis/gold_analysis.py

# วิเคราะห์ Netflix
python data_analysis/netflix_analysis.py
```

**ผลลัพธ์:**

| ชุดข้อมูล | กราฟ | รายงาน |
|-----------|------|--------|
| Gold | `data_analysis/outputs/charts/gold/` | `outputs/reports/summary_report.txt` |
| Netflix | `data_analysis/outputs/charts/netflix/` | `outputs/reports/netflix_summary_report.txt` |

### 3) Data Science — โมเดลพื้นฐาน

```powershell
python data_science/experiments/gold_price_forecast.py
```

ใช้ **Linear Regression** ทำนายแนวโน้มราคาทองเฉลี่ยรายปี ผลลัพธ์อยู่ที่ `data_science/outputs/forecast_report.txt`

---

## กราฟที่ได้ (สรุป)

### Gold
- ราคาเฉลี่ยรายปี (USD AM)
- แนวโน้มราคา AM/PM
- เปรียบเทียบ USD / GBP / EURO
- ฤดูกาลรายเดือน
- Heatmap ความสัมพันธ์
- การกระจายส่วนต่าง AM − PM

#### 📊 Gold Analysis Visualization
![Gold Yearly Average](data_analysis/outputs/charts/gold/01_yearly_average_usd.png)
*Example: Yearly Average Gold Price (USD AM)*

### Netflix
- สัดส่วน Movie vs TV Show
- ประเทศยอดนิยม
- จำนวนที่เพิ่มเข้า Netflix รายปี
- การกระจายปีฉาย / เรต / แนว (genre)
- ความยาวหนัง
- Movie vs TV แยกรายปี (กราฟซ้อน)

#### 📊 Netflix Analysis Visualization
![Netflix Content Type](data_analysis/outputs/charts/netflix/01_content_type_pie.png)
![Netflix Top Countries](data_analysis/outputs/charts/netflix/02_top_countries.png)
*Example: Content Type Distribution and Top Countries on Netflix*

---

## หมายเหตุ (Windows)

- ใช้ `python` แทนคำสั่ง `touch` (ไม่มีใน PowerShell)
- ถ้า `print` ภาษาไทยหรือ emoji แสดงผิด ลองตั้ง encoding:

```powershell
$env:PYTHONIOENCODING = "utf-8"
```

---

## ผู้พัฒนา

โปรเจกต์สำหรับการเรียนรู้ Data Engineering, Data Analysis และ Data Science
