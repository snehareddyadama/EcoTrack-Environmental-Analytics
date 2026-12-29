
import os
import requests
from dotenv import load_dotenv

# Load API credentials
load_dotenv()

API_KEY = os.getenv("OPENAQ_API_KEY")

BASE_URL = "https://api.openaq.org/v3"


def get_hyderabad_stations():

    if not API_KEY:
        raise ValueError(
            "OpenAQ API key not found. Check your .env file."
        )

    url = f"{BASE_URL}/locations"

    headers = {
        "X-API-Key": API_KEY
    }

    params = {
        "coordinates": "17.3850,78.4867",
        "radius": 25000,
        "iso": "IN",
        "limit": 100,
        "page": 1
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    stations = data.get("results", [])

    print("\n===== ECOTRACK DATA COLLECTION =====")

    print("City: Hyderabad")
    print("Stations found:", len(stations))

    for station in stations:

        print("\nStation:", station.get("name"))
        print("Location ID:", station.get("id"))

        sensors = station.get("sensors", [])

        for sensor in sensors:

            parameter = sensor.get("parameter", {})

            print(
                "Sensor:",
                parameter.get("name"),
                "| Sensor ID:",
                sensor.get("id"),
                "| Unit:",
                sensor.get("units")
            )

    return stations


if __name__ == "__main__":

    try:
        stations = get_hyderabad_stations()

        print("\nData collection completed.")

    except requests.exceptions.RequestException as error:
        print("API request failed:", error)

    except Exception as error:
        print("Error:", error)
