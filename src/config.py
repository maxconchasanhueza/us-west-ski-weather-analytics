from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

API_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

START_DATE = "2020-10-01"
END_DATE = "2025-04-30"

RESORTS = [
    {"resort_id": 1, "resort_name": "Vail", "state": "Colorado", "latitude": 39.6403, "longitude": -106.3742},
    {"resort_id": 2, "resort_name": "Park City", "state": "Utah", "latitude": 40.6514, "longitude": -111.5080},
    {"resort_id": 3, "resort_name": "Jackson Hole", "state": "Wyoming", "latitude": 43.5828, "longitude": -110.8220},
    {"resort_id": 4, "resort_name": "Palisades Tahoe", "state": "California", "latitude": 39.1969, "longitude": -120.2357},
]

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
    "snowfall_sum",
    "wind_speed_10m_max",
]