# ETL Pipeline สำหรับคลังคอนเทนต์ Netflix
# ขั้นตอน: อ่าน CSV -> แปลง/ทำความสะอาด -> บันทึกลง SQLite
import sqlite3
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _paths import PROCESSED_DIR, RAW_DIR

# รายการเรตที่ถือว่าถูกต้อง (ใช้กรองข้อมูลผิดพลาด)
VALID_RATINGS = {
    "TV-MA", "TV-14", "TV-PG", "R", "PG-13", "TV-Y7", "TV-Y",
    "PG", "TV-G", "NR", "G", "TV-Y7-FV", "NC-17", "UR",
}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """เปลี่ยนชื่อคอลัมน์เป็น snake_case"""
    df.columns = (
        df.columns.str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    return df


def _parse_duration(df: pd.DataFrame) -> pd.DataFrame:
    """แยก duration เช่น '90 min' หรือ '2 Seasons' เป็นตัวเลขกับหน่วย"""
    parsed = df["duration"].str.extract(
        r"^(?P<duration_amount>\d+)\s+(?P<duration_unit>.+)$"
    )
    df["duration_amount"] = pd.to_numeric(parsed["duration_amount"], errors="coerce")
    df["duration_unit"] = parsed["duration_unit"].str.strip().str.lower()
    return df


def _fix_swapped_rating_duration(df: pd.DataFrame) -> pd.DataFrame:
    """แก้แถวที่ rating กับ duration สลับกัน (เช่น rating='74 min')"""
    bad_mask = df["rating"].notna() & ~df["rating"].isin(VALID_RATINGS)
    if bad_mask.any():
        swap = df.loc[bad_mask, "rating"].str.extract(r"^(\d+)\s*min$")
        df.loc[bad_mask, "duration_amount"] = pd.to_numeric(swap[0], errors="coerce")
        df.loc[bad_mask, "duration_unit"] = "min"
        df.loc[bad_mask, "duration"] = df.loc[bad_mask, "rating"]
        df.loc[bad_mask, "rating"] = pd.NA
    return df


def transform_netflix(df: pd.DataFrame) -> pd.DataFrame:
    """รวมขั้นตอน Transform ทั้งหมด"""
    df = _normalize_columns(df.copy())

    # ตัดช่องว่างหน้า-หลังวันที่ แล้วแปลงเป็น datetime
    df["date_added"] = df["date_added"].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )
    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
    df["release_year"] = df["release_year"].astype("Int64")
    # แปลง type เป็น movie / tv_show
    df["content_type"] = df["type"].str.strip().str.lower().str.replace(" ", "_")

    # ดึงประเทศแรกจากรายการที่คั่นด้วย comma
    df["primary_country"] = (
        df["country"]
        .fillna("")
        .str.split(",")
        .str[0]
        .str.strip()
        .replace("", pd.NA)
    )

    df = _parse_duration(df)
    df = _fix_swapped_rating_duration(df)

    # ลบเรตที่ไม่อยู่ในรายการที่กำหนด
    invalid_rating = df["rating"].notna() & ~df["rating"].isin(VALID_RATINGS)
    df.loc[invalid_rating, "rating"] = pd.NA

    # ลบ show_id ซ้ำ
    df = df.drop_duplicates(subset=["show_id"], keep="first")

    # เลือกเฉพาะคอลัมน์ที่จะเก็บในฐานข้อมูล
    columns = [
        "show_id",
        "content_type",
        "title",
        "director",
        "cast",
        "country",
        "primary_country",
        "date_added",
        "release_year",
        "rating",
        "duration",
        "duration_amount",
        "duration_unit",
        "listed_in",
        "description",
    ]
    return df[columns]


def run_netflix_etl() -> None:
    print("เริ่มกระบวนการ ETL Pipeline (Netflix Titles)...")

    csv_path = RAW_DIR / "netflix_titles.csv"
    db_path = PROCESSED_DIR / "netflix_data.db"

    # --- EXTRACT ---
    try:
        raw = pd.read_csv(csv_path)
        print(f"Extract: โหลดข้อมูลดิบสำเร็จ จำนวน {len(raw):,} แถว")
    except FileNotFoundError:
        print(f"ไม่พบไฟล์ {csv_path}")
        return

    # --- TRANSFORM ---
    df = transform_netflix(raw)
    removed = len(raw) - len(df)
    null_date = df["date_added"].isna().sum()
    print(
        f"Transform: เหลือ {len(df):,} แถว "
        f"(ลบ duplicate {removed} แถว, date_added ว่าง {null_date} แถว)"
    )

    # --- LOAD ---
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    df.to_sql("netflix_titles", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Load: บันทึกลง {db_path} (ตาราง netflix_titles)")
    print("ETL Pipeline เสร็จสมบูรณ์")


if __name__ == "__main__":
    run_netflix_etl()
