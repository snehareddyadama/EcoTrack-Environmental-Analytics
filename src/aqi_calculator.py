
import pandas as pd
import numpy as np

from src.database import engine


# CPCB National AQI concentration breakpoints
# Concentration units:
# PM10, PM2.5, NO2, SO2, O3, NH3: µg/m³
# CO: mg/m³

BREAKPOINTS = {
    "pm25": [
        (0, 30, 0, 50),
        (30, 60, 50, 100),
        (60, 90, 100, 200),
        (90, 120, 200, 300),
        (120, 250, 300, 400),
        (250, float("inf"), 400, 500)
    ],

    "pm10": [
        (0, 50, 0, 50),
        (50, 100, 50, 100),
        (100, 250, 100, 200),
        (250, 350, 200, 300),
        (350, 430, 300, 400),
        (430, float("inf"), 400, 500)
    ],

    "no2": [
        (0, 40, 0, 50),
        (40, 80, 50, 100),
        (80, 180, 100, 200),
        (180, 280, 200, 300),
        (280, 400, 300, 400),
        (400, float("inf"), 400, 500)
    ],

    "so2": [
        (0, 40, 0, 50),
        (40, 80, 50, 100),
        (80, 380, 100, 200),
        (380, 800, 200, 300),
        (800, 1600, 300, 400),
        (1600, float("inf"), 400, 500)
    ],

    "o3": [
        (0, 50, 0, 50),
        (50, 100, 50, 100),
        (100, 168, 100, 200),
        (168, 208, 200, 300),
        (208, 748, 300, 400),
        (748, float("inf"), 400, 500)
    ],

    "co": [
        (0, 1, 0, 50),
        (1, 2, 50, 100),
        (2, 10, 100, 200),
        (10, 17, 200, 300),
        (17, 34, 300, 400),
        (34, float("inf"), 400, 500)
    ],

    "nh3": [
        (0, 200, 0, 50),
        (200, 400, 50, 100),
        (400, 800, 100, 200),
        (800, 1200, 200, 300),
        (1200, 1800, 300, 400),
        (1800, float("inf"), 400, 500)
    ],

    "pb": [
        (0, 0.5, 0, 50),
        (0.5, 1, 50, 100),
        (1, 2, 100, 200),
        (2, 3, 200, 300),
        (3, 3.5, 300, 400),
        (3.5, float("inf"), 400, 500)
    ]
}


AQI_CATEGORIES = [
    (0, 50, "Good"),
    (51, 100, "Satisfactory"),
    (101, 200, "Moderate"),
    (201, 300, "Poor"),
    (301, 400, "Very Poor"),
    (401, 500, "Severe")
]


# Calculate an individual pollutant sub-index
def calculate_sub_index(pollutant, concentration):

    pollutant = pollutant.lower()

    if pollutant not in BREAKPOINTS:
        return None

    if pd.isna(concentration) or concentration < 0:
        return None

    ranges = BREAKPOINTS[pollutant]

    for low, high, index_low, index_high in ranges:

        if low <= concentration <= high:

            if high == float("inf"):
                return 500

            index = (
                (index_high - index_low)
                / (high - low)
            ) * (concentration - low) + index_low

            return round(index)

    return 500


# Classify AQI
def get_aqi_category(aqi):

    if aqi is None:
        return "Insufficient Data"

    for low, high, category in AQI_CATEGORIES:

        if low <= aqi <= high:
            return category

    return "Severe"


# Calculate AQI from validated period-average concentrations
def calculate_aqi(concentrations):

    sub_indices = {}

    for pollutant, value in concentrations.items():

        index = calculate_sub_index(
            pollutant,
            value
        )

        if index is not None:
            sub_indices[pollutant] = index

    # CPCB minimum pollutant requirement
    if len(sub_indices) < 3:
        return {
            "aqi": None,
            "category": "Insufficient Data",
            "dominant_pollutant": None,
            "sub_indices": sub_indices
        }

    if not (
        "pm25" in sub_indices
        or "pm10" in sub_indices
    ):
        return {
            "aqi": None,
            "category": "Insufficient Data",
            "dominant_pollutant": None,
            "sub_indices": sub_indices
        }

    dominant = max(
        sub_indices,
        key=sub_indices.get
    )

    aqi = max(sub_indices.values())

    return {
        "aqi": aqi,
        "category": get_aqi_category(aqi),
        "dominant_pollutant": dominant,
        "sub_indices": sub_indices
    }


def analyze_data_availability():

    query = """
        SELECT
            m.station_id,
            m.station_name,
            s.pollutant,
            s.unit,
            COUNT(*) AS total_records,
            COUNT(DISTINCT p.measured_at) AS observations,
            MIN(p.measured_at) AS first_reading,
            MAX(p.measured_at) AS last_reading
        FROM pollution_measurements p
        JOIN sensors s
            ON p.sensor_id = s.sensor_id
        JOIN monitoring_stations m
            ON s.station_id = m.station_id
        GROUP BY
            m.station_id,
            m.station_name,
            s.pollutant,
            s.unit
    """

    df = pd.read_sql(query, engine)

    os.makedirs("reports/aqi", exist_ok=True)

    df.to_csv(
        "reports/aqi/data_availability.csv",
        index=False
    )

    print("\n===== AQI DATA AVAILABILITY =====")
    print(df.to_string(index=False))

    print("\nData availability report saved.")


if __name__ == "__main__":

    import os

    # Mathematical validation using a CPCB example
    test_result = calculate_sub_index(
        "pm25",
        45
    )

    print("PM2.5 concentration: 45 µg/m³")
    print("Expected sub-index: 75")
    print("Calculated sub-index:", test_result)

    # Test category
    print("AQI category:", get_aqi_category(75))

    # Inspect actual station data
    analyze_data_availability()

    print("\n===== ECOTRACK AQI MODULE COMPLETED =====")
