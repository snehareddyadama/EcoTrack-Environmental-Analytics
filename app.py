
import os
import pandas as pd
import streamlit as st
import plotly.express as px

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="EcoTrack | Air Quality Intelligence",
    page_icon="🌍",
    layout="wide"
)


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

load_dotenv()

@st.cache_resource
def get_engine():
    connection_url = URL.create(
        drivername="mysql+pymysql",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "ecotrack_db")
    )

    return create_engine(connection_url, pool_pre_ping=True)


# --------------------------------------------------
# 3. LOAD DATA FROM MYSQL
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_data():

    query = """
        SELECT
            pm.measurement_id,
            c.city_name,
            ms.station_id,
            ms.station_name,
            s.sensor_id,
            LOWER(s.pollutant) AS pollutant,
            s.unit,
            pm.measurement_value,
            pm.measured_at
        FROM pollution_measurements pm
        JOIN sensors s
            ON pm.sensor_id = s.sensor_id
        JOIN monitoring_stations ms
            ON s.station_id = ms.station_id
        JOIN cities c
            ON ms.city_id = c.city_id
        ORDER BY pm.measured_at DESC
    """

    engine = get_engine()

    with engine.connect() as connection:
        df = pd.read_sql(text(query), connection)

    df["measured_at"] = pd.to_datetime(df["measured_at"])
    df["measurement_value"] = pd.to_numeric(
        df["measurement_value"], errors="coerce"
    )

    df = df.dropna(
        subset=["measurement_value", "measured_at"]
    )

    return df


# --------------------------------------------------
# 4. DASHBOARD HEADER
# --------------------------------------------------

st.title("🌍 EcoTrack")
st.subheader("Environmental Pollution & Air Quality Intelligence")

st.markdown(
    "Monitor pollution measurements, compare monitoring stations, "
    "and explore historical environmental data for Hyderabad."
)

st.divider()


# --------------------------------------------------
# 5. LOAD DATABASE
# --------------------------------------------------

try:
    df = load_data()

except Exception as error:
    st.error("Unable to connect to the EcoTrack database.")
    st.warning(
        "Check that MySQL is running and your .env database "
        "credentials are correct."
    )
    st.stop()


if df.empty:
    st.warning("No pollution measurements are currently available.")
    st.stop()


# --------------------------------------------------
# 6. SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = sorted(df["city_name"].dropna().unique())

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

city_df = df[df["city_name"] == selected_city].copy()

stations = sorted(city_df["station_name"].dropna().unique())

selected_stations = st.sidebar.multiselect(
    "Select Monitoring Stations",
    stations,
    default=stations
)

pollutants = sorted(city_df["pollutant"].dropna().unique())

selected_pollutants = st.sidebar.multiselect(
    "Select Pollutants",
    pollutants,
    default=pollutants
)

min_date = city_df["measured_at"].min().date()
max_date = city_df["measured_at"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    filtered_df = city_df[
        (city_df["measured_at"].dt.date >= start_date)
        & (city_df["measured_at"].dt.date <= end_date)
        & (city_df["station_name"].isin(selected_stations))
        & (city_df["pollutant"].isin(selected_pollutants))
    ].copy()
else:
    filtered_df = city_df.iloc[0:0].copy()


# --------------------------------------------------
# 7. KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.header("Environmental Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Measurements",
    f"{len(filtered_df):,}"
)

col2.metric(
    "Monitoring Stations",
    filtered_df["station_id"].nunique()
)

col3.metric(
    "Pollutants / Parameters",
    filtered_df["pollutant"].nunique()
)

latest_reading = (
    filtered_df["measured_at"].max()
    if not filtered_df.empty else None
)

col4.metric(
    "Latest Reading",
    latest_reading.strftime("%d %b %Y %H:%M")
    if latest_reading is not None else "Unavailable"
)

st.divider()


# --------------------------------------------------
# 8. AQI DATA AVAILABILITY
# --------------------------------------------------

st.header("CPCB Air Quality Index Status")

st.warning(
    "Official CPCB AQI is currently unavailable. The present dataset "
    "does not contain sufficient hourly observations and averaging "
    "period coverage to calculate a valid CPCB AQI. The sub-index "
    "formula test is successful, but it is not a live AQI result."
)

st.caption(
    "EcoTrack will display an AQI only after the required pollutant "
    "observations, averaging periods, and data-validity conditions "
    "are satisfied."
)


# --------------------------------------------------
# 9. POLLUTANT DISTRIBUTION
# --------------------------------------------------

st.header("Pollutant Measurement Distribution")

if not filtered_df.empty:

    pollutant_counts = (
        filtered_df.groupby("pollutant")
        .size()
        .reset_index(name="records")
        .sort_values("records", ascending=False)
    )

    fig_distribution = px.bar(
        pollutant_counts,
        x="pollutant",
        y="records",
        color="pollutant",
        title="Number of Measurements by Pollutant",
        labels={
            "pollutant": "Pollutant / Parameter",
            "records": "Number of Records"
        }
    )

    st.plotly_chart(
        fig_distribution,
        use_container_width=True
    )

else:
    st.info("No records match the selected filters.")


# --------------------------------------------------
# 10. POLLUTANT TREND ANALYSIS
# --------------------------------------------------

st.header("Pollutant Trend Analysis")

if not filtered_df.empty:

    available_trends = sorted(
        filtered_df["pollutant"].unique()
    )

    selected_trend = st.selectbox(
        "Choose a pollutant for trend analysis",
        available_trends
    )

    trend_df = filtered_df[
        filtered_df["pollutant"] == selected_trend
    ].copy()

    trend_df = trend_df.sort_values("measured_at")

    fig_trend = px.scatter(
        trend_df,
        x="measured_at",
        y="measurement_value",
        color="station_name",
        hover_data=["unit"],
        title=f"{selected_trend.upper()} Measurements Over Time",
        labels={
            "measured_at": "Measurement Time",
            "measurement_value": "Concentration / Value",
            "station_name": "Monitoring Station"
        }
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )

    st.caption(
        "Points represent actual observations. A continuous trend "
        "should not be inferred from sparse or widely separated readings."
    )


# --------------------------------------------------
# 11. STATION COMPARISON
# --------------------------------------------------

st.header("Monitoring Station Comparison")

if not filtered_df.empty:

    comparison_pollutant = st.selectbox(
        "Select pollutant for station comparison",
        sorted(filtered_df["pollutant"].unique()),
        key="comparison_pollutant"
    )

    comparison_df = filtered_df[
        filtered_df["pollutant"] == comparison_pollutant
    ]

    station_summary = (
        comparison_df.groupby("station_name")[
            "measurement_value"
        ]
        .mean()
        .reset_index()
    )

    fig_station = px.bar(
        station_summary,
        x="station_name",
        y="measurement_value",
        title=f"Average {comparison_pollutant.upper()} by Station",
        labels={
            "station_name": "Monitoring Station",
            "measurement_value": "Mean Measured Value"
        }
    )

    st.plotly_chart(
        fig_station,
        use_container_width=True
    )

    st.caption(
        "Station averages are based on the available records in the "
        "selected period. Unequal sample counts may affect comparisons."
    )


# --------------------------------------------------
# 12. RAW MEASUREMENT DATA
# --------------------------------------------------

st.header("Measurement Records")

if not filtered_df.empty:

    display_df = filtered_df.sort_values(
        "measured_at",
        ascending=False
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv_data,
        file_name="ecotrack_measurements.csv",
        mime="text/csv"
    )

else:
    st.info("No measurement records to display.")


# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "EcoTrack | Environmental Pollution & Air Quality Intelligence "
    "| Data source: OpenAQ | Database: MySQL"
)
