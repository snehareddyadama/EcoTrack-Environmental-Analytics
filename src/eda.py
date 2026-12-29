
import os
import pandas as pd
import matplotlib.pyplot as plt

# Create output folder
os.makedirs("reports/eda", exist_ok=True)

# Load cleaned data
df = pd.read_csv("data/processed/ecotrack_cleaned.csv")

df["measured_at"] = pd.to_datetime(
    df["measured_at"],
    errors="coerce"
)

df["measurement_value"] = pd.to_numeric(
    df["measurement_value"],
    errors="coerce"
)

df = df.dropna(
    subset=["measured_at", "measurement_value"]
)

# Select air-pollution parameters
pollutants = df[
    df["parameter_category"] == "Air Pollutant"
].copy()

print("===== ECOTRACK EDA =====")
print("Total records:", len(df))
print("Air-pollution records:", len(pollutants))
print("\nPollutant summary:")
print(
    pollutants.groupby("pollutant")["measurement_value"]
    .agg(["count", "mean", "min", "max"])
)


# 1. Pollutant measurement distribution
def pollutant_distribution():
    counts = pollutants["pollutant"].value_counts()

    plt.figure(figsize=(10, 5))
    counts.plot(kind="bar")

    plt.title("EcoTrack - Records by Pollutant")
    plt.xlabel("Pollutant")
    plt.ylabel("Number of Measurements")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(
        "reports/eda/pollutant_distribution.png",
        dpi=300
    )
    plt.close()


# 2. PM2.5 concentration distribution
def pm25_distribution():
    data = pollutants[
        pollutants["pollutant"] == "pm25"
    ]["measurement_value"]

    if data.empty:
        print("PM2.5 data unavailable.")
        return

    plt.figure(figsize=(8, 5))
    plt.hist(data, bins=10, edgecolor="black")

    plt.title("EcoTrack - PM2.5 Distribution")
    plt.xlabel("PM2.5 Concentration (µg/m³)")
    plt.ylabel("Frequency")
    plt.tight_layout()

    plt.savefig(
        "reports/eda/pm25_distribution.png",
        dpi=300
    )
    plt.close()


# 3. Average PM2.5 by monitoring station
def station_comparison():
    data = pollutants[
        pollutants["pollutant"] == "pm25"
    ]

    if data.empty:
        print("PM2.5 station data unavailable.")
        return

    station_avg = (
        data.groupby("station_name")["measurement_value"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(11, 6))
    station_avg.plot(kind="bar")

    plt.title("Average PM2.5 by Monitoring Station")
    plt.xlabel("Monitoring Station")
    plt.ylabel("Average PM2.5 (µg/m³)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    plt.savefig(
        "reports/eda/pm25_station_comparison.png",
        dpi=300
    )
    plt.close()


# 4. PM2.5 and PM10 measurements over time
def pollution_trends():
    for pollutant in ["pm25", "pm10"]:

        data = pollutants[
            pollutants["pollutant"] == pollutant
        ].sort_values("measured_at")

        if data.empty:
            print(f"{pollutant} data unavailable.")
            continue

        plt.figure(figsize=(10, 5))

        plt.plot(
            data["measured_at"],
            data["measurement_value"],
            marker="o"
        )

        plt.title(f"{pollutant.upper()} Measurements Over Time")
        plt.xlabel("Measurement Date")
        plt.ylabel("Concentration (µg/m³)")
        plt.xticks(rotation=45)
        plt.tight_layout()

        plt.savefig(
            f"reports/eda/{pollutant}_trend.png",
            dpi=300
        )
        plt.close()


# Run all EDA functions
if __name__ == "__main__":

    pollutant_distribution()
    pm25_distribution()
    station_comparison()
    pollution_trends()

    print("\nEDA completed successfully!")
    print("Charts saved inside reports/eda/")
