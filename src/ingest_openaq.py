
import os
import requests

from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import text

from src.database import engine

load_dotenv()

API_KEY = os.getenv("OPENAQ_API_KEY")
BASE_URL = "https://api.openaq.org/v3"

HEADERS = {
    "X-API-Key": API_KEY
}


def api_get(endpoint, params=None):

    url = f"{BASE_URL}{endpoint}"

    response = requests.get(
        url,
        headers=HEADERS,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    return response.json()


def get_city_id(connection):

    result = connection.execute(
        text("""
            SELECT city_id
            FROM cities
            WHERE city_name = 'Hyderabad'
            LIMIT 1
        """)
    ).scalar()

    if result is None:
        raise ValueError(
            "Hyderabad is missing from the cities table."
        )

    return result


def save_station(connection, station, city_id):

    coordinates = station.get("coordinates") or {}

    connection.execute(
        text("""
            INSERT INTO monitoring_stations
            (
                openaq_location_id,
                station_name,
                city_id,
                latitude,
                longitude
            )
            VALUES
            (
                :location_id,
                :name,
                :city_id,
                :latitude,
                :longitude
            )
            ON DUPLICATE KEY UPDATE
                station_name = VALUES(station_name),
                latitude = VALUES(latitude),
                longitude = VALUES(longitude)
        """),
        {
            "location_id": station["id"],
            "name": station.get("name", "Unknown"),
            "city_id": city_id,
            "latitude": coordinates.get("latitude"),
            "longitude": coordinates.get("longitude")
        }
    )

    return connection.execute(
        text("""
            SELECT station_id
            FROM monitoring_stations
            WHERE openaq_location_id = :location_id
        """),
        {"location_id": station["id"]}
    ).scalar_one()


def save_sensor(connection, sensor, station_id):

    parameter = sensor.get("parameter") or {}

    connection.execute(
        text("""
            INSERT INTO sensors
            (
                openaq_sensor_id,
                station_id,
                pollutant,
                unit
            )
            VALUES
            (
                :sensor_id,
                :station_id,
                :pollutant,
                :unit
            )
            ON DUPLICATE KEY UPDATE
                station_id = VALUES(station_id),
                pollutant = VALUES(pollutant),
                unit = VALUES(unit)
        """),
        {
            "sensor_id": sensor["id"],
            "station_id": station_id,
            "pollutant": parameter.get("name", "unknown"),
            "unit": parameter.get("units", "unknown")
        }
    )

    return connection.execute(
        text("""
            SELECT sensor_id
            FROM sensors
            WHERE openaq_sensor_id = :openaq_id
        """),
        {"openaq_id": sensor["id"]}
    ).scalar_one()


def save_measurement(connection, sensor_id, reading):

    value = reading.get("value")

    datetime_info = reading.get("datetime") or {}
    measured_at = datetime_info.get("utc")

    if value is None or measured_at is None:
        return False

    measured_at = datetime.fromisoformat(
        measured_at.replace("Z", "+00:00")
    )

    # MySQL DATETIME stores UTC without timezone information.
    measured_at = measured_at.astimezone(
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
            "measured_at": measured_at
        }
    )

    return result.rowcount == 1


def collect_hyderabad_data():

    print("Starting EcoTrack data collection...")

    if not API_KEY:
        raise ValueError("OpenAQ API key is missing.")

    locations = api_get(
        "/locations",
        {
            "coordinates": "17.3850,78.4867",
            "radius": 25000,
            "iso": "IN",
            "limit": 100,
            "page": 1
        }
    ).get("results", [])

    print("Stations discovered:", len(locations))

    total_readings = 0
    new_readings = 0

    with engine.begin() as connection:

        city_id = get_city_id(connection)

        for station in locations:

            station_id = save_station(
                connection,
                station,
                city_id
            )

            location_id = station["id"]

            sensors = api_get(
                f"/locations/{location_id}/sensors",
                {"limit": 100, "page": 1}
            ).get("results", [])

            print(
                "\nStation:",
                station.get("name"),
                "| Sensors:",
                len(sensors)
            )

            latest = api_get(
                f"/locations/{location_id}/latest",
                {"limit": 100, "page": 1}
            ).get("results", [])

            for sensor in sensors:

                sensor_id = save_sensor(
                    connection,
                    sensor,
                    station_id
                )

                for reading in latest:

                    if reading.get("sensorsId") != sensor["id"]:
                        continue

                    total_readings += 1

                    if save_measurement(
                        connection,
                        sensor_id,
                        reading
                    ):
                        new_readings += 1

    print("\n===== ECOTRACK INGESTION SUMMARY =====")
    print("Readings received:", total_readings)
    print("New readings saved:", new_readings)
    print("Duplicate readings skipped:",
          total_readings - new_readings)
    print("Data collection completed.")


if __name__ == "__main__":

    try:
        collect_hyderabad_data()

    except requests.exceptions.RequestException as error:
        print("OpenAQ API error:", error)

    except Exception as error:
        print("EcoTrack error:", error)
