
import os
import requests
import pandas as pd

from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from sqlalchemy import text

from src.database import engine

load_dotenv()

API_KEY = os.getenv("OPENAQ_API_KEY")
BASE_URL = "https://api.openaq.org/v3"

HEADERS = {
    "X-API-Key": API_KEY
}


def fetch_historical_data(
    sensor_id,
    start_date,
    end_date
):

    all_records = []
    page = 1

    while True:

        url = f"{BASE_URL}/sensors/{sensor_id}/measurements"

        params = {
            "datetime_from": start_date,
            "datetime_to": end_date,
            "limit": 1000,
            "page": page
        }

        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            timeout=30
        )

        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            break

        all_records.extend(results)

        print(
            f"Sensor {sensor_id}: "
            f"Page {page}, "
            f"records {len(results)}"
        )

        if len(results) < 1000:
            break

        page += 1

    return all_records


def save_historical_data(sensor_id, records):

    inserted = 0

    with engine.begin() as connection:

        for record in records:

            value = record.get("value")

            date_info = record.get("datetimeFrom") or {}
            measured_at = date_info.get("utc")

            if value is None or measured_at is None:
                continue

            timestamp = datetime.fromisoformat(
                measured_at.replace("Z", "+00:00")
            )

            timestamp = timestamp.astimezone(
                timezone.utc
            ).replace(tzinfo=None)

            result = connection.execute(
                text("""
                    INSERT IGNORE INTO pollution_measurements
                    (
                        sensor_id,
                        measurement_value,
                        measured_at,
                        data_source
                    )
                    VALUES
                    (
                        :sensor_id,
                        :value,
                        :measured_at,
                        'OpenAQ'
                    )
                """),
                {
                    "sensor_id": sensor_id,
                    "value": value,
                    "measured_at": timestamp
                }
            )

            inserted += result.rowcount

    return inserted


def collect_all_historical_data():

    if not API_KEY:
        raise ValueError("OpenAQ API key missing.")

    # Initial historical backfill: last 30 days.
    end_date = datetime.now(timezone.utc)
    start_date = end_date - timedelta(days=30)

    start = start_date.isoformat()
    end = end_date.isoformat()

    with engine.connect() as connection:

        sensors = connection.execute(
            text("""
                SELECT
                    sensor_id,
                    openaq_sensor_id,
                    pollutant
                FROM sensors
                WHERE openaq_sensor_id IS NOT NULL
            """)
        ).mappings().all()

    print("Sensors available:", len(sensors))

    backup_records = []
    total_inserted = 0

    for sensor in sensors:

        openaq_id = sensor["openaq_sensor_id"]

        print(
            "\nCollecting:",
            sensor["pollutant"],
            "| OpenAQ Sensor:",
            openaq_id
        )

        try:

            records = fetch_historical_data(
                openaq_id,
                start,
                end
            )

            inserted = save_historical_data(
                sensor["sensor_id"],
                records
            )

            total_inserted += inserted

            for record in records:

                date_info = (
                    record.get("datetimeFrom") or {}
                )

                backup_records.append({
                    "sensor_id": sensor["sensor_id"],
                    "pollutant": sensor["pollutant"],
                    "value": record.get("value"),
                    "measured_at": date_info.get("utc")
                })

            print("Records received:", len(records))
            print("New records inserted:", inserted)

        except requests.exceptions.RequestException as error:

            print("Sensor collection failed:", error)

    if backup_records:

        os.makedirs("data/processed", exist_ok=True)

        df = pd.DataFrame(backup_records)

        df.to_csv(
            "data/processed/historical_pollution.csv",
            index=False
        )

        print("\nCSV backup created successfully.")

    print("\n===== HISTORICAL COLLECTION SUMMARY =====")
    print("Total sensors:", len(sensors))
    print("New historical records:", total_inserted)
    print("Historical collection completed.")


if __name__ == "__main__":

    collect_all_historical_data()
