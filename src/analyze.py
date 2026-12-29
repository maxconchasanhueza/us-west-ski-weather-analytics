from pathlib import Path
import pandas as pd
from scipy.stats import kruskal

PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")
METRICS = ["snowfall_sum", "wind_speed_10m_max", "temperature_2m_mean"]


def load_winter_data() -> pd.DataFrame:
    fact = pd.read_csv(PROCESSED_DIR / "fact_weather_daily.csv")
    dim_resorts = pd.read_csv(PROCESSED_DIR / "dim_resorts.csv")[["resort_id", "resort_name"]]
    return fact.merge(dim_resorts, on="resort_id", how="left")


def build_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for resort, g in df.groupby("resort_name"):
        row = {"resort_name": resort, "n_days": len(g)}
        for col in METRICS:
            q25, med, q75 = g[col].quantile([0.25, 0.50, 0.75])
            row[f"{col}_mean"] = g[col].mean()
            row[f"{col}_q25"] = q25
            row[f"{col}_median"] = med
            row[f"{col}_q75"] = q75
            row[f"{col}_iqr"] = q75 - q25
            row[f"{col}_p90"] = g[col].quantile(0.90)
            row[f"{col}_p95"] = g[col].quantile(0.95)
        row["powder_day_pct"] = g["is_powder_day"].mean() * 100
        row["melt_day_pct"] = g["is_melt_day"].mean() * 100
        rows.append(row)
    return pd.DataFrame(rows).sort_values("resort_name").round(2)


def run_kruskal_tests(df: pd.DataFrame) -> pd.DataFrame:
    results = []
    for col in ["snowfall_sum", "wind_speed_10m_max"]:
        groups = [g[col].dropna().to_numpy() for _, g in df.groupby("resort_name")]
        stat, p_val = kruskal(*groups)
        results.append({"metric": col, "h_statistic": round(float(stat), 2), "p_value": p_val})
    return pd.DataFrame(results)



def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = load_winter_data()
    build_summary_table(df).to_csv(REPORTS_DIR / "resort_summary.csv", index=False)
    run_kruskal_tests(df).to_csv(REPORTS_DIR / "kruskal_results.csv", index=False)


if __name__ == "__main__":
    main()
