from pathlib import Path
import pandas as pd
from src.config import PROCESSED_DIR, RAW_DIR, RESORTS

WINTER_MONTHS = {12, 1, 2, 3}


def get_winter_season_label(date: pd.Timestamp) -> str:
    """Etiqueta dic–mar como 'YYYY-(YYYY+1)'; fuera de esa ventana devuelve 'Off-season'."""
    if date.month in (12, 1, 2):
        return f"{date.year}-{date.year + 1}"
    if date.month == 3:
        return f"{date.year - 1}-{date.year}"
    return "Off-season"


def audit_raw_data(df: pd.DataFrame) -> None:
    """Imprime un resumen rápido de calidad antes de transformar."""
    print(f"Filas raw: {len(df):,} | Columnas: {len(df.columns)}")
    nulls = df.isna().sum()
    nulls = nulls[nulls > 0]
    if len(nulls) > 0:
        print("Nulos por columna:")
        print(nulls)
    else:
        print("Sin valores nulos en el CSV raw.")


def run_transform(raw_filename: str = "ski_resorts_weather_raw.csv") -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    raw_path = Path(RAW_DIR) / raw_filename

    df = pd.read_csv(raw_path)
    audit_raw_data(df)

    df["date"] = pd.to_datetime(df["time"])
    df = df.drop(columns=["time"]).sort_values(["resort_id", "date"]).reset_index(drop=True)

    # 1. Variables calculadas sobre la serie continua (evita cortes en el borde de dic/mar)
    df["snowfall_7d_rolling"] = (
        df.groupby("resort_id")["snowfall_sum"]
        .transform(lambda s: s.rolling(7, min_periods=1).sum())
    )
    df["winter_season"] = df["date"].apply(get_winter_season_label)
    df["is_winter_window"] = df["date"].dt.month.isin(WINTER_MONTHS).astype(int)
    df["is_powder_day"] = (df["snowfall_sum"] >= 15.0).astype(int)
    df["is_wind_hold_risk"] = (df["wind_speed_10m_max"] >= 50.0).astype(int)
    df["is_melt_day"] = (df["temperature_2m_mean"] > 0.0).astype(int)

    # 2. Filtro final a ventana invernal (diciembre–marzo)
    fact_winter = df[df["is_winter_window"] == 1].copy()

    # 3. Dimensión resorts
    dim_resorts = pd.DataFrame(RESORTS)
    dim_resorts.to_csv(PROCESSED_DIR / "dim_resorts.csv", index=False)

    # 4. Dimensión fechas (solo fechas presentes en fact_winter)
    dates = pd.DataFrame({"date": sorted(fact_winter["date"].unique())})
    dates["year"] = dates["date"].dt.year
    dates["month"] = dates["date"].dt.month
    dates["month_name"] = dates["date"].dt.strftime("%b")
    dates["day_of_week"] = dates["date"].dt.day_name()
    dates["is_weekend"] = (dates["date"].dt.dayofweek >= 5).astype(int)
    dates["winter_season"] = dates["date"].apply(get_winter_season_label)
    dates.to_csv(PROCESSED_DIR / "dim_date.csv", index=False)

    # 5. Tabla de hechos
    fact_cols = [
        "date",
        "resort_id",
        "winter_season",
        "is_winter_window",
        "temperature_2m_max",
        "temperature_2m_min",
        "temperature_2m_mean",
        "precipitation_sum",
        "snowfall_sum",
        "snowfall_7d_rolling",
        "wind_speed_10m_max",
        "is_powder_day",
        "is_wind_hold_risk",
        "is_melt_day",
    ]
    fact_winter[fact_cols].to_csv(PROCESSED_DIR / "fact_weather_daily.csv", index=False)

    print(f"Filas winter (dic-mar): {len(fact_winter):,}")
    print(f"Archivos exportados en: {PROCESSED_DIR}")
