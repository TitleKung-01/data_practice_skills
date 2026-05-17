"""
วิเคราะห์ข้อมูลราคาทอง — สร้างกราฟและรายงานสรุป
รันจาก root โปรเจกต์: python data_analysis/gold_analysis.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import sqlite3

# path ไปยังโปรเจกต์และฐานข้อมูลที่ ETL สร้างไว้
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data_engineering" / "processed" / "gold_market.db"
CHARTS_DIR = Path(__file__).resolve().parent / "outputs" / "charts" / "gold"
REPORTS_DIR = Path(__file__).resolve().parent / "outputs" / "reports"


def load_gold_data() -> pd.DataFrame:
    """โหลดข้อมูลจาก SQLite และสร้างคอลัมน์เสริมสำหรับวิเคราะห์"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM gold_prices", conn)
    conn.close()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    # ราคาเฉลี่ยระหว่างช่วงเช้า-บ่าย แยกตามสกุลเงิน
    df["usd_avg"] = (df["usd_am"] + df["usd_pm"]) / 2
    df["gbp_avg"] = (df["gbp_am"] + df["gbp_pm"]) / 2
    df["euro_avg"] = (df["euro_am"] + df["euro_pm"]) / 2
    return df


def print_summary(df: pd.DataFrame, report_path: Path) -> None:
    """พิมพ์และบันทึกสถิติสรุปลงไฟล์ข้อความ"""
    lines = [
        "=== Gold Market Data Summary ===",
        f"Records: {len(df):,}",
        f"Date range: {df['date'].min().date()} to {df['date'].max().date()}",
        "",
        "--- USD (AM) ---",
        df["usd_am"].describe().to_string(),
        "",
        "--- USD daily spread (AM - PM) ---",
        (df["usd_am"] - df["usd_pm"]).describe().to_string(),
        "",
        "--- Yearly average USD (AM) ---",
        df.groupby("year")["usd_am"].mean().round(2).tail(10).to_string(),
    ]
    text = "\n".join(lines)
    print(text)
    report_path.write_text(text, encoding="utf-8")


def plot_yearly_average(df: pd.DataFrame) -> None:
    """กราฟเส้น: ราคาทองเฉลี่ยรายปี (USD ช่วงเช้า)"""
    yearly = df.groupby("year")["usd_am"].mean()
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(yearly.index, yearly.values, marker="o", color="#D4AF37", linewidth=2)
    ax.set_title(f"Average Yearly Gold Price (USD AM) [{yearly.index.min()} - {yearly.index.max()}]")
    ax.set_xlabel("Year")
    ax.set_ylabel("Average Price (USD)")
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_yearly_average_usd.png", dpi=150)
    plt.close()


def plot_usd_timeseries(df: pd.DataFrame) -> None:
    """กราฟเส้น: ราคา USD ช่วง AM และ PM ตลอดช่วงเวลา"""
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(df["date"], df["usd_am"], label="USD AM", alpha=0.85, linewidth=0.8)
    ax.plot(df["date"], df["usd_pm"], label="USD PM", alpha=0.85, linewidth=0.8)
    ax.set_title("Gold Price Over Time (USD London Fix)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_usd_am_pm_timeseries.png", dpi=150)
    plt.close()


def plot_recent_currencies(df: pd.DataFrame, years: int = 5) -> None:
    """เปรียบเทียบราคาทอง 3 สกุลเงิน ในช่วง N ปีล่าสุด"""
    recent = df[df["date"] >= df["date"].max() - pd.DateOffset(years=years)]
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(recent["date"], recent["usd_avg"], label="USD (avg AM/PM)")
    ax.plot(recent["date"], recent["gbp_avg"], label="GBP (avg AM/PM)")
    ax.plot(recent["date"], recent["euro_avg"], label="EURO (avg AM/PM)")
    ax.set_title(f"Gold Price by Currency — Last {years} Years")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_currency_comparison_recent.png", dpi=150)
    plt.close()


def plot_monthly_seasonality(df: pd.DataFrame) -> None:
    """กราฟแท่ง: ราคาเฉลี่ยแยกตามเดือน (ดูฤดูกาล)"""
    monthly = df.groupby(df["date"].dt.month)["usd_avg"].mean()
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(month_names, monthly.values, color="#C9A227", edgecolor="#8B7500")
    ax.set_title("Average Gold Price by Month (USD, all years)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Average Price (USD)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_monthly_seasonality.png", dpi=150)
    plt.close()


def plot_correlation_heatmap(df: pd.DataFrame) -> None:
    """Heatmap: ความสัมพันธ์ระหว่างราคาแต่ละคอลัมน์"""
    cols = ["usd_am", "usd_pm", "gbp_am", "gbp_pm", "euro_am", "euro_pm"]
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="YlOrBr", ax=ax, square=True)
    ax.set_title("Correlation Between Price Columns")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_correlation_heatmap.png", dpi=150)
    plt.close()


def plot_am_pm_spread_distribution(df: pd.DataFrame) -> None:
    """Histogram: การกระจายของส่วนต่างราคา AM ลบ PM"""
    spread = df["usd_am"] - df["usd_pm"]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(spread, bins=50, color="#D4AF37", edgecolor="white")
    ax.axvline(spread.mean(), color="red", linestyle="--", label=f"Mean: {spread.mean():.2f}")
    ax.set_title("Distribution of USD AM - PM Spread")
    ax.set_xlabel("Spread (USD)")
    ax.set_ylabel("Frequency")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "06_am_pm_spread_histogram.png", dpi=150)
    plt.close()


def run_analysis() -> None:
    """ฟังก์ชันหลัก: โหลดข้อมูล -> สรุป -> สร้างกราฟทั้งหมด"""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}\n"
            "Run ETL first: python data_engineering/pipelines/etl_pipeline_gold.py"
        )

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    print("Loading data from gold_market.db...")
    df = load_gold_data()
    print(f"Loaded {len(df):,} rows\n")

    print_summary(df, REPORTS_DIR / "summary_report.txt")

    print("\nGenerating charts...")
    plot_yearly_average(df)
    plot_usd_timeseries(df)
    plot_recent_currencies(df)
    plot_monthly_seasonality(df)
    plot_correlation_heatmap(df)
    plot_am_pm_spread_distribution(df)

    print(f"\nDone. Charts: {CHARTS_DIR.resolve()}")
    print(f"Report: {REPORTS_DIR / 'summary_report.txt'}")


if __name__ == "__main__":
    run_analysis()
