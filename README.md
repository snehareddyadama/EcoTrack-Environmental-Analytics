# 🌍 EcoTrack – Environmental Pollution & Air Quality Intelligence

### A Data Analytics Project using Python, MySQL, Streamlit, and Tableau

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![MySQL](https://img.shields.io/badge/Database-MySQL-orange?logo=mysql)
![Pandas](https://img.shields.io/badge/Data%20Analysis-Pandas-150458?logo=pandas)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit)
![Tableau](https://img.shields.io/badge/Visualization-Tableau%20Public-E97627?logo=tableau)
![Status](https://img.shields.io/badge/Project-Completed-success)

## 📌 Project Overview

**EcoTrack** is an environmental data analytics project designed to collect, process, analyze, and visualize air pollution measurements from monitoring stations in Hyderabad, India.

The project uses environmental data from the **OpenAQ API** and combines Python-based data processing, MySQL database management, exploratory data analysis, an experimental AQI calculation module, and interactive dashboards.

EcoTrack transforms raw environmental measurements into meaningful visual insights that help explore pollutant distributions, compare monitoring stations, and understand data coverage.

## 🎯 Project Objectives

- Collect environmental measurements from OpenAQ.
- Store structured pollution data in a MySQL database.
- Clean and preprocess raw environmental datasets using Python.
- Perform Exploratory Data Analysis (EDA).
- Develop an experimental pollutant sub-index calculation module.
- Build an interactive Streamlit dashboard.
- Create an interactive Tableau Public dashboard.
- Analyze pollutant distributions and monitoring station coverage.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| MySQL | Relational database management |
| SQLAlchemy | Python–MySQL connectivity |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Streamlit | Interactive web dashboard |
| Tableau Public | Business intelligence dashboard |
| OpenAQ API | Environmental data collection |
| Git & GitHub | Version control and project hosting |

## 🏗️ Project Architecture

```text
              OpenAQ API
                   |
                   v
          Data Collection
             (Python)
                   |
                   v
          MySQL Database
                   |
                   v
        Data Preprocessing
             (Pandas)
                   |
                   v
       Exploratory Data Analysis
          (Matplotlib)
                   |
          +--------+--------+
          |                 |
          v                 v
    AQI Prototype      Processed Data
                            |
                   +--------+--------+
                   |                 |
                   v                 v
             Streamlit         Tableau Public
             Dashboard          Dashboard
```

## 📊 Key Features

### 1. Environmental Data Collection
- Retrieves monitoring station and sensor information through OpenAQ API.
- Collects pollutant measurements.
- Organizes environmental data for further analysis.

### 2. MySQL Database Management
The project uses four relational tables:

- `cities`
- `monitoring_stations`
- `sensors`
- `pollution_measurements`

Foreign key relationships maintain data consistency between cities, monitoring stations, sensors, and measurements.

### 3. Data Preprocessing
- Handles missing and invalid values.
- Removes negative measurement values.
- Prepares clean datasets for analysis.
- Generates pollutant-wise summary datasets.

### 4. Exploratory Data Analysis
Visual analysis includes:
- Pollutant distribution.
- PM2.5 concentration distribution.
- PM2.5 comparison across monitoring stations.
- PM2.5 observations over time.
- PM10 observations over time.

### 5. Experimental AQI Calculation
- Implements a prototype pollutant sub-index calculation.
- Demonstrates pollutant concentration classification.
- Provides a foundation for extending the system towards CPCB-based AQI computation.

**Note:** The current implementation is an experimental prototype, not an official CPCB AQI reporting system. The available observations do not satisfy the full data sufficiency and averaging requirements for official AQI calculation.

### 6. Streamlit Dashboard
The interactive dashboard provides:
- Environmental data summaries.
- Pollutant selection.
- Monitoring station filters.
- Measurement trend visualizations.
- Station comparisons.
- Raw data inspection.
- CSV data download.

### 7. Tableau Public Dashboard

Five visualizations were developed:

| No. | Visualization | Purpose |
|---|---|---|
| 1 | Pollutant Distribution | Analyze measurement counts by pollutant |
| 2 | PM2.5 Station Comparison | Compare available PM2.5 readings across stations |
| 3 | PM2.5 vs PM10 Analysis | Compare particulate matter concentrations |
| 4 | Monitoring Station Map | Visualize geographical station locations |
| 5 | Pollutant Data Coverage Heatmap | Identify station-wise pollutant data availability |

The dashboard also includes interactive pollutant and station filters and map-based filtering.

## 📈 Dataset Information

**Data Source:** OpenAQ API  
**Geographical Coverage:** Hyderabad, Telangana, India

Current processed dataset:

| Metric | Value |
|---|---:|
| Cities | 1 |
| Monitoring Stations | 14 |
| Sensors | 130 |
| Pollution Measurements | 130 |
| Missing Values | 0 |
| Negative Values | 0 |

Pollutants and environmental parameters include PM2.5, PM10, O3, SO2, CO, NO2, temperature, relative humidity, and wind measurements.

**Data limitation:** The current dataset is relatively small, with most station–pollutant combinations containing only one observation. Therefore, the visualizations represent available measurements and data coverage rather than continuous pollution trends or statistically robust station rankings.

## 📁 Project Folder Structure

```text
EcoTrack/
│
├── app.py
├── export_tableau_data.py
│
├── src/
│   ├── database.py
│   ├── ingest_openaq.py
│   ├── historical_data.py
│   ├── preprocessing.py
│   ├── eda.py
│   └── aqi_calculator.py
│
├── data/
│   ├── processed/
│   │   ├── ecotrack_cleaned.csv
│   │   ├── air_pollutants.csv
│   │   └── pollutant_summary.csv
│   │
│   └── tableau/
│       └── ecotrack_tableau_data.csv
│
├── reports/
│   └── eda/
│       ├── pollutant_distribution.png
│       ├── pm25_distribution.png
│       ├── pm25_station_comparison.png
│       ├── pm25_trend.png
│       └── pm10_trend.png
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*The structure above represents the main project files; adjust it to match your final repository.*

## ⚙️ Installation and Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/snehareddyadama/EcoTrack-Environmental-Analytics
```

```bash
cd ecotrack
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root.


### Step 5: Create the MySQL database

```sql
CREATE DATABASE ecotrack_db;
```

Create the required tables using the database schema provided in the project.

### Step 6: Run the application

Start the Streamlit dashboard:

```bash
streamlit run app.py
```

Run individual processing modules when required:

```bash
python -m src.preprocessing
```

```bash
python -m src.eda
```

```bash
python -m src.aqi_calculator
```

*Run data collection scripts separately when refreshing the dataset. Follow the configured OpenAQ API requirements.*

## 📷 Project Screenshots


| Streamlit dashboard | `streamlit_dashboard.png` |
| Pollutant distribution | `pollutant_distribution.png` |
| PM2.5 comparison | `pm25_comparison.png` |
| PM2.5 vs PM10 | `pm25_pm10.png` |
| Monitoring station map | `station_map.png` |
| Tableau heatmap | `pollutant_heatmap.png` |
| Final Tableau dashboard | `.png` |


## 🚀 Future Enhancements

- Increase historical environmental data coverage.
- Integrate additional monitoring stations and cities.
- Implement full CPCB AQI calculation with required averaging and validity checks.
- Add time-series forecasting when sufficient historical observations are available.
- Develop automated data refresh pipelines.
- Introduce advanced geographical pollution analysis.
- Deploy the Streamlit dashboard online.
- Improve dashboard performance and data quality monitoring.

## 💡 Skills Demonstrated

- Data Collection using REST APIs
- Python Programming
- Data Cleaning and Preprocessing
- SQL and Relational Database Management
- Exploratory Data Analysis
- Data Visualization
- Dashboard Development
- Business Intelligence
- Data Interpretation
- Analytical Problem Solving

## 👩‍💻 Author

**ADAMA SNEHA REDDY**

