"""
Data Science — baseline linear regression on yearly average gold price.
Run from project root: python data_science/experiments/gold_price_forecast.py
"""

from pathlib import Path

import pandas as pd
import sqlite3
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data_engineering" / "processed" / "gold_market.db"
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "outputs"


def run_forecast() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}\n"
            "Run ETL first: python data_engineering/pipelines/etl_pipeline_gold.py"
        )

    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("SELECT date, usd_am FROM gold_prices", conn)
    conn.close()

    df["date"] = pd.to_datetime(df["date"])
    yearly = df.groupby(df["date"].dt.year)["usd_am"].mean().reset_index()
    yearly.columns = ["year", "avg_price"]

    X = yearly[["year"]].values
    y = yearly["avg_price"].values

    model = LinearRegression()
    model.fit(X, y)
    preds = model.predict(X)

    mae = mean_absolute_error(y, preds)
    r2 = r2_score(y, preds)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report = OUTPUT_DIR / "forecast_report.txt"
    lines = [
        "=== Gold Price Forecast (Linear Regression Baseline) ===",
        f"Years trained: {int(yearly['year'].min())} - {int(yearly['year'].max())}",
        f"MAE: {mae:.2f} USD",
        f"R2: {r2:.4f}",
        f"Slope (USD per year): {model.coef_[0]:.2f}",
        f"Intercept: {model.intercept_:.2f}",
        "",
        "--- Sample predictions ---",
    ]
    for year, actual, pred in zip(yearly["year"].tail(5), y[-5:], preds[-5:]):
        lines.append(f"{int(year)}: actual={actual:.2f}, predicted={pred:.2f}")

    text = "\n".join(lines)
    print(text)
    report.write_text(text, encoding="utf-8")
    print(f"\nReport saved: {report.resolve()}")


if __name__ == "__main__":
    run_forecast()
