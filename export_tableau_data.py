
import os
import pandas as pd

from sqlalchemy import text
from src.database import engine

query = """
SELECT
    c.city_name,
    c.state,
    ms.station_id,
    ms.station_name,
    ms.latitude,
    ms.longitude,
    s.sensor_id,
    s.pollutant,
    s.unit,
    pm.measurement_id,
    pm.measurement_value,
    pm.measured_at
FROM pollution_measurements pm
JOIN sensors s
    ON pm.sensor_id = s.sensor_id
JOIN monitoring_stations ms
    ON s.station_id = ms.station_id
JOIN cities c
    ON ms.city_id = c.city_id
ORDER BY pm.measured_at
"""

os.makedirs("data/tableau", exist_ok=True)

with engine.connect() as connection:
    df = pd.read_sql(text(query), connection)

df.to_csv(
    "data/tableau/ecotrack_tableau_data.csv",
    index=False
)

print("Tableau export completed!")
print("Total records:", len(df))
print("Exported file: data/tableau/ecotrack_tableau_data.csv")
