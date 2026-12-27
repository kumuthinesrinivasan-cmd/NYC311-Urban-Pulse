# URBAN PULSE
## NYC 311 Service Request Analysis and KPI Dashboard


## 1. Project Overview

Urban Pulse is a data analysis project on New York City 311 service requests. It studies agency workload, how long requests take to resolve and borough wise distribution and service perfomance. The project uses python for data extraction and cleaning, MYSQL for data storage and SQL analysis, Pandas for data manipulation, Matplotlib, Plotly for visualisation and Streamlit for dashboard development.


## 2. Objectives

- Collect, clean and prepare about 100,000 service requests.
- Create calculated fields for closure, resolution time and time-based analysis.
- Answer 15 analytic tasks using Python and SQL.
- Track five key performance indicators.
- Develop an interactive Streamlit dashboard
- Turn the results into practical recommendations.


## 3. Dataset

| Item | Detail |
|---|---|
| Dataset | NYC 311 Service Requests |
| Dataset link | https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2020-to-Present/erm2-nwe9 |
| Source | NYC Open Data |
| Records | 100,000 |
| Original columns | 11 |
| Calculated columns | 8 |
| Final columns | 18 (`due_date` removed) |
| Period covered | One month [7/12/2026 - 16/12/2026] |


## 4. Tools Used

| Tool | Purpose |
|---|---|
| Python and Pandas | Cleaning, calculations and analysis |
| SQL [urban_pulse_db] | Analytical queries |
| Plotly | Charts and maps |
| Streamlit | Dashboard |
| VS Code and GitHub | Development and submission |


## 5. Data Dictionary

| Column | Type | Meaning | Analytical purpose |
|---|---|---|---|
| unique_key | int64 | Request ID | Count requests |
| created_date | str | Date and time opened | Trends and resolution time |
| agency | str | Responding agency | Workload and agency filter |
| complaint_type | str | Complaint category | Top categories and filter |
| descriptor | str | Complaint detail | Complaint detail |
| borough | str | NYC borough | Area demand and filter |
| status | str | Recorded request status | Status and closure rate |
| latitude | float64 | North-south position | Geographic mapping |
| longitude | float64 | East-west position | Geographic mapping |
| closed_date | str | Date and time closed | Resolution time |
| due_date | str | Target date (removed, 99.73% empty) | Not used |
| closed | bool | Whether the request is closed (calculated) | Closure and open KPIs |
| resolution_duration | str | Time from opening to closing (calculated) | Readable duration |
| created_year | int64 | Year opened (calculated) | Time grouping |
| created_month_name | str | Month name (calculated) | Monthly trend |
| created_month | int64 | Month number (calculated) | Month sorting |
| created_weekday | str | Day of week (calculated) | Weekday demand |
| created_hour | int64 | Hour opened, 0 to 23 (calculated) | Hourly demand |
| resolution_hours | float64 | Resolution time in hours (calculated) | Median, over 72 hours, statistics |


## 6. Data Cleaning

The NYC 311 dataset was prepared for analysis using python and pandas

The following preprocessing activities were included:
1. **Categorical data handling:** Categorical data are trimmed and converted into title case.
2. **Date Handling:** Used the `created_date` and `closed_date` for time-based analysis.
3. **Flagging invalid dates:** `closed_date` ahead of `created_date` and invalid `closed_date- while the status is not marked closed were flagged as NaT.
4. **Resolution time calculation:** Resolution time(hrs) were calculated from `created_date` and `closed_date`.
5. **Closure indicator:** Created `Closed` field to identify the recorded closed and not-closed requests.
6. **Handling null values:** Null values in borough, latitude, longitude, descriptor were filled using appropriate measures.
7. **Temporal features:** Created `created_year`, `created_month`, `created_weekday`, `created_hour` for trend analysis.
8. **Ourlier investigation:** Potential outliers in `resolution_hours` and `longitude` were capped for futher investigation.

| Field | Before cleaning | After cleaning |
|---|---|---|
| descriptor | 1,841 missing | 0 missing |
| latitude | 1,477 missing | 0 missing |
| longitude | 1,477 missing | 0 missing |
| closed_date | 33,368 missing | 36,417 missing |
| due_date | 99,732 missing | Column removed |
| borough | 6 categories | 5 categories |
| resolution_hours | Not present | 35,959 missing |


## 7. Statistical Analysis and outllier detection

Resolution time in hours, after outlier capping:

**Descriptive Statistics**

| Measure | Value |
|---|---|
| Valid records | 64,041 |
| Mean | 14.03 |
| Median | 2.99 |
| Standard deviation | 19.41 |
| Minimum | 0.00 |
| Maximum | 54.12 |

Most requests are resolved quickly, while a smaller group takes much longer. The median is therefore a better measure of the typical request than the mean.


**IQR based outlier investigation**

| Measure | Value |
|---|---|
| Q1 / Q3 | 0.86 / 22.17 |
| IQR | 21.30 |
| Upper limit (Q3 + 1.5 × IQR) | 54.12 |

Values above the upper limit were flagged for further investigation

**Skewness Analysis**
| Measure | Value |
|---|---|
| Skewness | 2.27 (strongly right-skewed) |
| Kurtosis | 5.44 |

The calculated skewness of `resolution_hours` was 2.27 indicating a strongly right skewed distributionn.

Most requests have shorter resolution durations, while a smaller fraction have much longer durations.

** Visualisation**

Histograms, and box plots were created using python to examine the distribution and investigate outliers.

## 8. Database storage and SQL analysis

## 8.1 Database Configuration

- Database name: `urban_pulse-db`
- Table name: `service_request`
- Total records loaded: 100,000
- Total columns: 18

## 8.2 Data loading and validation

The cleaned dataset was loaded into MySQL Workbench.

The following validations were performed:
- Total number of records
- Table structure and Column datatypes
- Missing value counts

## 8.3 15 Analytic Tasks
1. Total request volume
2. Top 10 complaint categories
3. Agency workload distribution
4. Request volume by borough
5. Monthly request trend
6. Demand by weekday and hour
7. Recorded request statuses
8. Descriptive statistics for resolution duration
9. Median resolution duration by complaint category
10. Median resolution duration by agency
11. IQR-based outlier investigation
12. Resolution-time skewness and distribution
13. Geographic complaint concentration
14. Recorded closure-rate comparison
15. High-volume categories with long resolution duration

## 9. Streamlit Dashboard

Interactive dashboard was developed using streamlit to explore the data.

## 9.1 Dashboard features

- Interactive filters(by borough, agency, complaint type, date range)
- Data visualisation and analytical charts
- KPI metrics
- key findings and insights

## 9.2 KPI (Key Perfomance Indicators)

| KPI | Value (no filters) |
|---|---|
| Total requests | 100,000 |
| Recorded closure | 64.04% |
| Open requests | 35,959 |
| Median resolution | 2.99 hours |
| Over 72 hours | 7.67% |

## 10. Key Insights

🏛️ **Workload is highly concentrated:** NYPD and HPD receive 69% of requests.

🚓 **NYPD flatters the city average:** NYPD (noise, illegal parking, blocked driveways, abandoned vehicles) closes 99% of its requests, typically within 2 hours.

🚗 **Parking, driveways and noise dominate:** they should be targeted for prevention and enforcement at repeat locations.

🏠 **Housing is the biggest backlog:** HPD closes only 29% of its requests, driven by high request volume and long resolution hours, so HPD staffing and case follow-up need review.

🔥 **Heat and hot water is the most urgent service gap:** high volume and a 54-hour resolution duration need attention, especially ahead of winter.

⏰ **Demand peaks in the morning:** requests surge from 6 AM and peak around 10 AM.

⏳ **Unfinished work is mostly "In Progress":** it makes up 89% of unclosed requests, which need immediate follow-up.

📉 **Averages mislead:** the typical request takes 3 hours, but slow cases push the average far higher, so the median is the better measure for analysis.

📍 **Complaints cluster by area:** they are tightest in Manhattan, the western Bronx and northern-to-central Brooklyn, while Queens is more spread out and Staten Island is sparse.

🎯 **The Bronx is underserved:** it closes only 55% of its cases while accounting for 21% of requests. HPD's requests are concentrated in the Bronx, so it should be reinforced with staff and resources.

🏙️ **Small agencies are falling behind:** OOS, TLC and DOHMH have very low closure rates and long resolution durations despite low request volumes, so they need more staffing and follow-up.


## 11. Limitations

🔸 Many records have no resolution duration, so duration results cover only part of the data.

🔸 Capping outliers can understate very long delays.

🔸 The dataset changes over time, so results depend on the extraction date and selected sample.

🔸 A closed status does not confirm that the problem was solved.

🔸 The data shows reported problems, not every problem that occurs.


## 12. Future Perspectives

🔹 Forecast request demand to support staff planning.

🔹 Predict requests at risk of exceeding 72 hours.

🔹 Compare boroughs using requests per 1,000 residents.

🔹 Add weather and season data to explain demand changes.

🔹 Connect to live data for real-time monitoring.

## 13. Project Links

- **GitHub repository:** https://github.com/kumuthinesrinivasan-cmd/nyc311-urban-pulse

- **Notebook:** https://nbviewer.org/github/kumuthinesrinivasan-cmd/NYC311-Urban-Pulse/blob/main/NYC_DF_fixed.ipynb

- **Live dashboard:** https://nyc311-urban-pulse.streamlit.app/

## 14. Conclusion

Urban Pulse takes raw 311 records through cleaning, analysis and visualisation using python SQL to provide meaningful insights that can help understand the service demand and resolution patterns. The Streamlit dashboard gives decision makers a clear starting point for where to act first.
