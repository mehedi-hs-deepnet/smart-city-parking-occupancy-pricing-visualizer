# 🚗 Smart City Parking Occupancy & Pricing Visualizer

<p align="center">
  <strong>Turning Parking Data into Smart Urban Insights</strong>
  <br>
  An interactive data analysis and visualization project for exploring parking occupancy, pricing patterns, facility performance, and estimated revenue.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas" />
  <img src="https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?logo=plotly" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Completed-success" />
</p>

---

## 📌 Table of Contents

- [🌆 Project Overview](#-project-overview)
- [🎯 Project Objectives](#-project-objectives)
- [✨ Key Features](#-key-features)
- [📊 Interactive Dashboard](#-interactive-dashboard)
- [📈 Data Visualizations](#-data-visualizations)
- [🧹 Data Preprocessing](#-data-preprocessing)
- [🛠️ Technology Stack](#️-technology-stack)
- [📁 Project Structure](#-project-structure)
- [⚙️ Installation & Setup](#️-installation--setup)
- [🚀 Run the Dashboard](#-run-the-dashboard)
- [📂 Dataset Information](#-dataset-information)
- [🔮 Future Improvements](#-future-improvements)
- [👨‍💻 Author](#-author)

---

## 🌆 Project Overview

**Smart City Parking Occupancy & Pricing Visualizer** is a data analysis and interactive visualization project designed to explore urban parking activities and uncover meaningful insights from parking-related data.

The project analyzes parking occupancy, facility capacity, hourly pricing, traffic congestion, parking duration, and estimated revenue across different city zones and parking facilities.

It transforms raw parking records into a structured, cleaned dataset and presents the findings through interactive charts, geographical maps, and a modern Streamlit dashboard.

The ultimate goal is to make parking data easier to understand and help explore how data analytics can support smarter urban parking management.

## 🎯 Project Objectives

- Analyze parking occupancy patterns across different zones and facilities.
- Identify peak parking hours and high-demand periods.
- Explore parking pricing variations across city zones.
- Evaluate facility-wise and zone-wise estimated revenue.
- Understand the relationship between occupancy, pricing, and revenue.
- Visualize the geographical distribution of parking facilities.
- Build an interactive dashboard for exploring parking data.

## ✨ Key Features

| Feature | Description |
|---|---|
| 🧹 Data Cleaning | Handles missing values, duplicates, invalid records, and outliers |
| 🔍 Exploratory Data Analysis | Explores distributions, patterns, and relationships |
| 📊 Data Visualization | Generates multiple analytical visualizations |
| 🗺️ Geographical Analysis | Visualizes parking facilities using latitude and longitude |
| 💰 Revenue Analysis | Analyzes estimated revenue by facility, zone, and hour |
| 🅿️ Occupancy Analysis | Examines occupancy levels and available parking capacity |
| 🎛️ Interactive Filters | Filters data by zone, facility, date, and hour |
| 📈 KPI Cards | Displays important parking performance indicators |
| 📥 CSV Export | Downloads filtered parking records |
| 🌐 Streamlit Dashboard | Provides an interactive interface for data exploration |

## 📊 Interactive Dashboard

The project includes a modern, interactive dashboard built with **Streamlit and Plotly**.

### 🖥️ Dashboard Preview

<!-- Replace the image path with your actual screenshot path -->
<p align="center">
  <img src="docs/screenshots/ss 1.png" alt="Smart City Parking Dashboard Overview" width="100%" />
</p>

<p align="center">
  <em>Smart City Parking Dashboard — Interactive Overview</em>
</p>


### Dashboard Sections

**1. 🏠 Overview**

- Total parking facilities
- Total parking capacity
- Average occupancy percentage
- Estimated total revenue
- Average hourly parking rate
- Average available parking bays
- Daily occupancy trend
- Revenue share by zone
- Facility capacity utilization
- Hourly estimated revenue

**2. 🅿️ Occupancy Analysis**

- Zone-wise hourly occupancy heatmap
- Hourly occupancy profile
- Occupancy distribution
- Identification of high-occupancy facilities

**3. 💰 Revenue & Pricing**

- Facility-wise revenue ranking
- Zone-wise average hourly pricing
- Occupancy vs. pricing vs. revenue analysis
- Daily revenue trend

**4. 📍 Geographical Map**

- Interactive parking facility locations
- Facility capacity represented by bubble size
- Average occupancy represented by color
- Location-based exploration

**5. 🗂️ Data Explorer**

- Filtered dataset preview
- Interactive data table
- Summary statistics
- Download filtered data as CSV

### Dashboard Filters

Users can interactively filter the dashboard using:

- 📍 Zone selection
- 🏢 Parking facility selection
- 📅 Date range
- ⏰ Hour of day
- 🚨 High-occupancy alert threshold

All dashboard charts and KPI cards update according to the selected filters.

## 📈 Data Visualizations

The project contains nine reusable visualization functions in `src/visualization.py`.

| No. | Visualization | Purpose |
|---:|---|---|
| 01 | 📍 Parking Facility Location Map | Shows geographical distribution of facilities |
| 02 | 🅿️ Capacity Utilization by Facility | Compares average occupancy across facilities |
| 03 | 🔥 Zone-Hour Occupancy Heatmap | Identifies busy zones and peak hours |
| 04 | 📈 Daily Occupancy Trend | Analyzes occupancy changes over time |
| 05 | 💰 Facility Revenue Analysis | Compares estimated revenue across facilities |
| 06 | 💵 Zone-wise Revenue Analysis | Identifies revenue contribution by zone |
| 07 | 💲 Zone-wise Average Hourly Rate | Compares parking prices across zones |
| 08 | 📊 Occupancy-Pricing-Revenue Analysis | Explores relationships among key variables |
| 09 | ⏰ Hourly Revenue Analysis | Identifies revenue patterns throughout the day |

These visualizations help transform numerical parking records into understandable analytical insights.

## 🧹 Data Preprocessing

A dedicated preprocessing pipeline is implemented in:

`src/preprocessing.py`

The preprocessing workflow includes:

1. Loading the raw parking dataset.
2. Inspecting dataset structure and data types.
3. Handling missing values.
4. Detecting and removing duplicate records.
5. Validating timestamps and numerical values.
6. Checking parking capacity constraints.
7. Detecting and treating outliers.
8. Performing feature engineering.
9. Recalculating estimated revenue.
10. Validating the final cleaned dataset.
11. Exporting the processed dataset as CSV.

### Dataset Processing Summary

| Metric | Result |
|---|---:|
| Original Records | 28,800 |
| Final Records | 28,800 |
| Parking Facilities | 40 |
| City Zones | 10 |
| Original Features | 18 |
| Final Features | 21 |
| Duplicate Rows | 0 |
| Duplicate Event IDs | 0 |
| Missing Values After Processing | 0 |

**Result:** The preprocessing pipeline successfully produced a cleaned dataset containing 28,800 records and 21 features.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Plotly | Interactive charts and maps |
| Streamlit | Interactive dashboard development |
| Jupyter Notebook | Exploratory analysis and experimentation |

## 📁 Project Structure

```text
smart_city_parking/
│
├── data/
│   ├── raw/
│   │   └── parking_data.csv
│   │
│   └── processed/
│       └── cleaned_parking_data.csv
│
├── notebooks/
│   ├── 01_data_preprocessing.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   └── 03_data_visualization.ipynb
│
├── src/
│   ├── preprocessing.py
│   └── visualization.py
│
├── dashboard/
│   └── app.py
│
├── screenshots/
│   └── dashboard_overview.png
│
├── README.md
└── requirements.txt
```

## ⚙️ Installation & Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/smart-city-parking.git
```

### 2. Navigate to the Project Directory

```bash
cd smart-city-parking
```

### 3. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

If you do not have a `requirements.txt` file yet, install the main packages manually:

```bash
pip install pandas numpy matplotlib seaborn plotly streamlit jupyter
```

## 🚀 Run the Dashboard

From the project root directory, execute:

```bash
streamlit run dashboard/app.py
```

The dashboard will open in your default browser.

If it does not open automatically, visit:

```text
http://localhost:8501
```

**Important:** Make sure the processed dataset exists at:

```text
data/processed/cleaned_parking_data.csv
```

## 📂 Dataset Information

The project analyzes a parking dataset containing **28,800 records** and **21 processed features**.

The dataset covers:

- 40 parking facilities
- 10 city zones
- Parking timestamps
- Facility capacity
- Occupied and available parking bays
- Geographic coordinates
- Hourly parking rates
- Average parking duration
- Traffic congestion index
- Occupancy percentage
- Estimated revenue
- Weekend and time-based features
- Occupancy status

The processed dataset is used by the visualization module and interactive dashboard.

## 🔮 Future Improvements

Potential future extensions of this project include:

- 🤖 Machine Learning-based parking occupancy prediction.
- 🔮 Parking demand forecasting.
- 💡 Dynamic parking pricing recommendations.
- 📍 Real-time parking availability integration.
- 🚦 Traffic congestion prediction.
- 📱 Mobile-friendly parking information interface.
- 🧠 Intelligent parking facility recommendation system.

## 👨‍💻 Author

**Your Name**

Student | Aspiring Data Analyst | Python & Machine Learning Enthusiast

📌 Project: Smart City Parking Occupancy & Pricing Visualizer

---

<p align="center">
  <strong>🚗 Making Urban Parking Smarter Through Data!</strong>
  <br>
  <sub>Built with Python, Data Analytics, Visualization & Streamlit.</sub>
</p>
