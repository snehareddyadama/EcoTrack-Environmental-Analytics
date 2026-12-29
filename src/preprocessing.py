
import os
import pandas as pd

from src.database import engine


# Parameters used for air pollution analysis
AIR_POLLUTANTS = [
    "pm25",
    "pm10",
    "no2",
    "so2",
    "co",
    "o3",
    "no",
    "nox",
    "pm1"
]

# Other environmental parameters
ENVIRONMENTAL_PARAMETERS = [
    "temperature",
    "relativehumidity",
    "wind_speed",
    "wind_direction"
]


def load_data():
    """Load pollution measurements from MySQL."""

    query = """
        SELECT
            p.measurement_id,
            c.city_name,
            m.station_name,
            s.pollutant,
            s.unit,
            p.measurement_value,
            p.measured_at,
            p.data_source
        FROM pollution_measurements p
        JOIN sensors s
            ON p.sensor_id = s.sensor_id
        JOIN monitoring_stations m
            ON s.station_id = m.station_id
        JOIN cities c
            ON m.city_id = c.city_id
    """

    df = pd.read_sql(query, engine)

    print("Data loaded successfully!")
    print("Total records:", len(df))

    return df


def clean_data(df):
    """Clean and validate measurement data."""

    df = df.copy()

    # Normalize pollutant names
    df["pollutant"] = (
        df["pollutant"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # Convert measurement values to numeric
    df["measurement_value"] = pd.to_numeric(
        df["measurement_value"],
        errors="coerce"
    )

    # Convert timestamps
    df["measured_at"] = pd.to_datetime(
        df["measured_at"],
        errors="coerce",
        utc=True
    )

    # Remove rows with missing essential values
    df = df.dropna(
        subset=[
            "pollutant",
            "measurement_value",
            "measured_at"
        ]
    )

    # Remove negative measurements
    df = df[df["measurement_value"] >= 0]

    # Remove duplicate measurement IDs
    df = df.drop_duplicates(
        subset=["measurement_id"]
    )

    # Create parameter category
    df["parameter_category"] = df["pollutant"].apply(
        lambda x: (
            "Air Pollutant"
            if x in AIR_POLLUTANTS
            else "Environmental Parameter"
        )
    )

    # Convert timestamps to UTC-naive for CSV consistency
    df["measured_at"] = (
        df["measured_at"]
        .dt.tz_convert("UTC")
        .dt.tz_localize(None)
    )

    df = df.sort_values("measured_at")

    print("\nData cleaning completed!")
    print("Clean records:", len(df))

    return df


def save_data(df):
    """Save cleaned data and summary files."""

    os.makedirs("data/processed", exist_ok=True)

    # Save complete cleaned dataset
    df.to_csv(
        "data/processed/ecotrack_cleaned.csv",
        index=False
    )

    # Save pollutant-only dataset
    pollutants = df[
        df["parameter_category"] == "Air Pollutant"
    ]

    pollutants.to_csv(
        "data/processed/air_pollutants.csv",
        index=False
    )

    # Save parameter summary
    summary = (
        df.groupby(
            ["pollutant", "unit", "parameter_category"]
        )
        .agg(
            total_records=("measurement_value", "count"),
            average_value=("measurement_value", "mean"),
            minimum_value=("measurement_value", "min"),
            maximum_value=("measurement_value", "max")
        )
        .reset_index()
    )

    summary.to_csv(
        "data/processed/pollutant_summary.csv",
        index=False
    )

    print("\nFiles saved successfully!")
    print("1. ecotrack_cleaned.csv")
    print("2. air_pollutants.csv")
    print("3. pollutant_summary.csv")


def main():
    df = load_data()

    print("\nOriginal data preview:")
    print(df.head())

    cleaned_df = clean_data(df)

    print("\nCleaned data preview:")
    print(cleaned_df.head())

    save_data(cleaned_df)

    print("\n===== ECOTRACK PREPROCESSING COMPLETE =====")


if __name__ == "__main__":
    main()
