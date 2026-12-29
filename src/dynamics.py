from pathlib import Path
import numpy as np
import pandas as pd

PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")


def load_with_season() -> pd.DataFrame:
    fact = pd.read_csv(PROCESSED_DIR / "fact_weather_daily.csv")
    dim_resorts = pd.read_csv(PROCESSED_DIR / "dim_resorts.csv")[["resort_id", "resort_name"]]
    df = fact.merge(dim_resorts, on="resort_id", how="left")

    dt = pd.to_datetime(df["date"])
    start_year = np.where(dt.dt.month == 12, dt.dt.year, dt.dt.year - 1)
    df["season_id"] = [f"{y}-{str(y + 1)[-2:]}" for y in start_year]
    return df.sort_values(["resort_name", "season_id", "date"]).reset_index(drop=True)

def add_spells_and_windows(df: pd.DataFrame, dry_threshold: float = 0.5) -> pd.DataFrame:
    g = df.groupby(["resort_name", "season_id"], group_keys=False)

    df["snow_3d_sum"] = g["snowfall_sum"].transform(lambda s: s.rolling(3, min_periods=1).sum())
    df["snow_5d_sum"] = g["snowfall_sum"].transform(lambda s: s.rolling(5, min_periods=1).sum())

    is_dry = df["snowfall_sum"] < dry_threshold
    spell_block = (~is_dry).groupby([df["resort_name"], df["season_id"]]).cumsum()
    df["dry_spell_days"] = is_dry.groupby([df["resort_name"], df["season_id"], spell_block]).cumsum()
    return df
def summarize_dynamics(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for resort, g in df.groupby("resort_name"):
        rows.append({
            "resort_name": resort,
            "snow_3d_p90": g["snow_3d_sum"].quantile(0.90),
            "snow_3d_max": g["snow_3d_sum"].max(),
            "snow_5d_p90": g["snow_5d_sum"].quantile(0.90),
            "dry_spell_median": g["dry_spell_days"].median(),
            "dry_spell_p90": g["dry_spell_days"].quantile(0.90),
            "dry_spell_max": g["dry_spell_days"].max(),
        })
    return pd.DataFrame(rows).round(2)


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    df = add_spells_and_windows(load_with_season())
    summarize_dynamics(df).to_csv(REPORTS_DIR / "dynamics_summary.csv", index=False)


if __name__ == "__main__":
    main()
