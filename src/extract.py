import time
import requests
import pandas as pd
from src.config import (
    API_ARCHIVE_URL,
    DAILY_VARIABLES,
    END_DATE,
    RAW_DIR,
    RESORTS,
    START_DATE,
)


def fetch_resort_weather(resort: dict) -> pd.DataFrame:
    params = {
        "latitude": resort["latitude"],
        "longitude": resort["longitude"],
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": "auto",
    }

    response = requests.get(API_ARCHIVE_URL, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()

    daily_data = payload.get("daily", {})
    df = pd.DataFrame(daily_data)
    df["resort_id"] = resort["resort_id"]
    return df


def run_extract() -> pd.DataFrame:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    frames = []

    for resort in RESORTS:
        print(f"Descargando {resort['resort_name']} ({resort['state']})...")
        df = fetch_resort_weather(resort)
        frames.append(df)
        time.sleep(0.5)

    combined = pd.concat(frames, ignore_index=True)
    output_path = RAW_DIR / "ski_resorts_weather_raw.csv"
    combined.to_csv(output_path, index=False)
    print(f"Guardado en {output_path} ({len(combined):,} filas).")
    return combined
