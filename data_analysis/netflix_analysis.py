"""
วิเคราะห์คลังคอนเทนต์ Netflix — สร้างกราฟและรายงานสรุป
รันจาก root โปรเจกต์: python data_analysis/netflix_analysis.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data_engineering" / "processed" / "netflix_data.db"
CHARTS_DIR = Path(__file__).resolve().parent / "outputs" / "charts" / "netflix"
REPORTS_DIR = Path(__file__).resolve().parent / "outputs" / "reports"


def load_netflix_data() -> pd.DataFrame:
    """โหลดข้อมูลจาก SQLite และเตรียมคอลัมน์ปีที่เพิ่มเข้า Netflix"""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT * FROM netflix_titles", conn)
    conn.close()
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    df["added_year"] = df["date_added"].dt.year
    return df


def print_summary(df: pd.DataFrame, report_path: Path) -> None:
    """สรุปจำนวน Movie/TV, ประเทศ, เรต และแนวโน้มรายปี"""
    movies = (df["content_type"] == "movie").sum()
    shows = (df["content_type"] == "tv_show").sum()
    lines = [
        "=== Netflix Catalog Summary ===",
        f"Total titles: {len(df):,}",
        f"Movies: {movies:,} ({movies / len(df) * 100:.1f}%)",
        f"TV Shows: {shows:,} ({shows / len(df) * 100:.1f}%)",
        f"Release years: {int(df['release_year'].min())} - {int(df['release_year'].max())}",
        f"Date added range: {df['date_added'].min()} to {df['date_added'].max()}",
        "",
        "--- Top 10 countries ---",
        df["primary_country"].value_counts().head(10).to_string(),
        "",
        "--- Top 10 ratings ---",
        df["rating"].value_counts().head(10).to_string(),
        "",
        "--- Titles added per year (last 10 years) ---",
        df["added_year"].value_counts().sort_index().tail(10).to_string(),
    ]
    text = "\n".join(lines)
    print(text)
    report_path.write_text(text, encoding="utf-8")


def plot_content_type(df: pd.DataFrame) -> None:
    """กราฟวงกลม: สัดส่วน Movie กับ TV Show"""
    counts = df["content_type"].value_counts()
    labels = ["Movie" if i == "movie" else "TV Show" for i in counts.index]
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = ["#E50914", "#221F1F"]
    ax.pie(counts.values, labels=labels, autopct="%1.1f%%", colors=colors, startangle=90)
    ax.set_title("Netflix Catalog: Movies vs TV Shows")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "01_content_type_pie.png", dpi=150)
    plt.close()


def plot_top_countries(df: pd.DataFrame, top_n: int = 15) -> None:
    """กราฟแท่งแนวนอน: ประเทศที่มีคอนเทนต์มากที่สุด"""
    top = df["primary_country"].value_counts().head(top_n)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=top.values, y=top.index, hue=top.index, palette="Reds_r", legend=False, ax=ax)
    ax.set_title(f"Top {top_n} Countries on Netflix")
    ax.set_xlabel("Number of Titles")
    ax.set_ylabel("Country")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "02_top_countries.png", dpi=150)
    plt.close()


def plot_added_by_year(df: pd.DataFrame) -> None:
    """กราฟแท่ง: จำนวนเรื่องที่เพิ่มเข้า Netflix ในแต่ละปี"""
    yearly = df["added_year"].dropna().astype(int).value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.bar(yearly.index.astype(str), yearly.values, color="#E50914", edgecolor="#831010")
    ax.set_title("Titles Added to Netflix per Year")
    ax.set_xlabel("Year Added")
    ax.set_ylabel("Count")
    plt.xticks(rotation=45)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "03_titles_added_per_year.png", dpi=150)
    plt.close()


def plot_release_year_distribution(df: pd.DataFrame) -> None:
    """Histogram: การกระจายของปีที่คอนเทนต์ออกฉาย"""
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.hist(df["release_year"], bins=40, color="#B81D24", edgecolor="white")
    ax.set_title("Distribution of Release Years")
    ax.set_xlabel("Release Year")
    ax.set_ylabel("Number of Titles")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "04_release_year_histogram.png", dpi=150)
    plt.close()


def plot_rating_distribution(df: pd.DataFrame) -> None:
    """กราฟแท่ง: จำนวนคอนเทนต์แยกตามระดับเรต"""
    ratings = df["rating"].value_counts().head(12)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=ratings.values, y=ratings.index, hue=ratings.index, palette="rocket", legend=False, ax=ax)
    ax.set_title("Content Rating Distribution")
    ax.set_xlabel("Count")
    ax.set_ylabel("Rating")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "05_rating_distribution.png", dpi=150)
    plt.close()


def plot_top_genres(df: pd.DataFrame, top_n: int = 12) -> None:
    """กราฟแท่ง: หมวดหมู่/แนวที่ปรากฏบ่อย (แยกจาก listed_in)"""
    genres = (
        df["listed_in"]
        .dropna()
        .str.split(", ")
        .explode()
        .value_counts()
        .head(top_n)
    )
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.barplot(x=genres.values, y=genres.index, hue=genres.index, palette="magma", legend=False, ax=ax)
    ax.set_title(f"Top {top_n} Genres / Categories")
    ax.set_xlabel("Number of Titles")
    ax.set_ylabel("Genre")
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "06_top_genres.png", dpi=150)
    plt.close()


def plot_movie_duration(df: pd.DataFrame) -> None:
    """Histogram: ความยาวหนัง (นาที) เฉพาะ content_type = movie"""
    movies = df[(df["content_type"] == "movie") & (df["duration_unit"] == "min")]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.hist(movies["duration_amount"].dropna(), bins=35, color="#E50914", edgecolor="white")
    ax.set_title("Movie Duration Distribution (minutes)")
    ax.set_xlabel("Duration (min)")
    ax.set_ylabel("Count")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "07_movie_duration_histogram.png", dpi=150)
    plt.close()


def plot_movie_vs_tv_by_year(df: pd.DataFrame) -> None:
    """กราฟแท่งซ้อน: Movie vs TV ที่เพิ่มเข้ามาแยกรายปี"""
    subset = df[df["added_year"].notna()].copy()
    subset["added_year"] = subset["added_year"].astype(int)
    pivot = (
        subset.groupby(["added_year", "content_type"])
        .size()
        .unstack(fill_value=0)
    )
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot.plot(kind="bar", stacked=True, ax=ax, color=["#E50914", "#564d4d"])
    ax.set_title("Movies vs TV Shows Added per Year")
    ax.set_xlabel("Year Added")
    ax.set_ylabel("Count")
    ax.legend(["Movie", "TV Show"])
    plt.xticks(rotation=45)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "08_movie_vs_tv_added_stacked.png", dpi=150)
    plt.close()


def run_analysis() -> None:
    """ฟังก์ชันหลัก: โหลดข้อมูล -> สรุป -> สร้างกราฟทั้งหมด"""
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}\n"
            "Run ETL first: python data_engineering/pipelines/etl_pipeline_netflix.py"
        )

    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    print("Loading data from netflix_data.db...")
    df = load_netflix_data()
    print(f"Loaded {len(df):,} titles\n")

    print_summary(df, REPORTS_DIR / "netflix_summary_report.txt")

    print("\nGenerating charts...")
    plot_content_type(df)
    plot_top_countries(df)
    plot_added_by_year(df)
    plot_release_year_distribution(df)
    plot_rating_distribution(df)
    plot_top_genres(df)
    plot_movie_duration(df)
    plot_movie_vs_tv_by_year(df)

    print(f"\nDone. Charts: {CHARTS_DIR.resolve()}")
    print(f"Report: {REPORTS_DIR / 'netflix_summary_report.txt'}")


if __name__ == "__main__":
    run_analysis()
