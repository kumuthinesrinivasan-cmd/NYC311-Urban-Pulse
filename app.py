import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
from pathlib import Path

FOLDER = Path(__file__).parent

st.set_page_config(page_title="Urban Pulse", layout="wide")

card_colour = st.get_option("theme.secondaryBackgroundColor")
st.html(f"""<style>
[class*='st-key-card'] {{background: {card_colour};}}
[data-testid="stMain"] h1, [data-testid="stMain"] h2 {{color: #101C33 !important; font-size: 1.8rem !important;}}
[data-testid="stMain"] [id^="task-"] {{color: #6B7890 !important; font-size: 1.15rem !important;}}
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {{color: #101C33 !important;}}
[data-testid="stMetricValue"] {{color: #101C33 !important;}}
</style>""")

raw_df = pd.read_csv(FOLDER /"with_due.csv")
raw_df = pd.DataFrame(raw_df)

clean_df = pd.read_csv(FOLDER /"project_nyc.csv")
clean_df = pd.DataFrame(clean_df)

cap = pd.read_csv(FOLDER /"cap.csv")
cap = pd.DataFrame(cap)

# DASHBOARD

def dashboard():

    # sidebar

    st.sidebar.header("Filters")
    df = clean_df
    data = cap
    for column in ["borough", "agency", "complaint_type"]:
        label = column.replace("_", " ").title()
        picked = st.sidebar.multiselect(label, sorted(clean_df[column].dropna().unique()))
        if picked:
            df = df[df[column].isin(picked)]    
            data = data[data[column].isin(picked)]


    dates = pd.to_datetime(df["created_date"])
    all_dates = pd.to_datetime(df["created_date"]).dt.date
    first, last = all_dates.min(), all_dates.max()
    picked_dates = st.sidebar.date_input("Created date", (first, last),
                                         min_value=first, max_value=last)
    if len(picked_dates) == 2:
        start, end = picked_dates
        df = df[(dates.dt.date >= start) & (dates.dt.date <= end)]
        data = data[(dates.dt.date >= start) & (dates.dt.date <= end)]

    st.sidebar.header("Dataset details")
    with st.sidebar.container(border=True):
        st.write("Dataset : ", "NYC 311 Service Requests")
        st.write("Total records :  ", "1,00,000")
        st.write("Original dataset columns :  ", "11")
        st.write("Calculated columns :  ", "8")

    st.sidebar.header("Data files")
    st.sidebar.download_button("Download raw file", raw_df.to_csv(index=False),
                               "raw.csv", width="stretch",type="primary")
    st.sidebar.download_button("Download cleaned file", clean_df.to_csv(index=False),
                               "cleaned.csv", width="stretch",type="primary")   

    st.header(":blue[Executive KPI Dashboard]")
    st.write("Key Service Request Performance Indicators")

    total = closed_percent = open_count = median = Over_72 = "-"
    closed_value = 0
    if len(df) > 0:
        is_closed = df["status"].str.strip().str.lower() == "closed"
        hours = df["resolution_hours"]
        hours = hours[hours > 0]          
        Hours = data["resolution_hours"]
        Hours = Hours[Hours > 0]
        total = f"{df['unique_key'].nunique():,}"
        closed_value = is_closed.mean() * 100
        closed_percent = f"{closed_value:.2f}%"
        open_count = f"{(~is_closed).sum():,}"
        if len(hours) > 0:
            median = f"{df["resolution_hours"].median():.2f} h"
        if len(Hours) >0:
            Over_72 = f"{(Hours > 72).mean() * 100:.2f}%"


    # KPI Dashboard Features

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1.container(border=True, height=220, key="card1"):
            st.metric("Total requests", total)
            st.badge("Unique IDs", color="blue")

    with col2.container(border=True, height=220, key="card2"):
        st.write("Recorded closure")
        donut = go.Figure(go.Pie(values=[closed_value, 100 - closed_value],
                                 labels=["Closed", "Not closed"],
                                 hole=0.75, sort=False, textinfo="none",
                                 ))
        donut.add_annotation(text=closed_percent, showarrow=False, font_size=22)
        donut.update_layout(height=120, showlegend=False, margin=dict(l=0, r=40, t=0, b=0),
                            paper_bgcolor="rgba(0,0,0,0)")
        donut.update_traces(marker_colors=["#0D9488", "#D9E1EC"])
        st.plotly_chart(donut, config={"displayModeBar": False})    

    with col3.container(border=True, height=220, key="card3"):
            st.metric("Open requests", open_count)
            st.badge("Not marked closed", color="orange")
    
    with col4.container(border=True, height=220, key="card4"):
        st.metric("Median resolution", median)
        st.badge("Valid durations", color="green")
    
    with col5.container(border=True, height=220, key="card5"):
        st.metric("Over 72 hours", Over_72)
        st.badge("Valid durations", color="orange")
        explore = st.button("Explore more",type="primary")

    # explore
    
    def show_breakdown(column):
        df = cap[cap["resolution_hours"] > 0].copy()
        if len(data) == 0:
            st.info("No data to show")
            return
        df["over_72"] = data["resolution_hours"] > 72
        table = df.groupby(column, as_index=False).agg(
            valid_requests=("over_72", "size"),
            over_72 = ("over_72", "sum")
        ).sort_values(by ="over_72",ascending=False)   

        chart = px.bar(table.head(10), x="over_72", y=column, orientation="h", title="Resolution duration exceeding 72 hrs")
        chart.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        chart.update_yaxes(autorange="reversed", title_text = column )
        chart.update_xaxes(title_text = "resolution hours")

        left, right = st.columns(2)
        with left:
            st.plotly_chart(chart)
        with right:
            st.dataframe(table, hide_index=True)

    if explore:
        tab1, tab2, tab3 = st.tabs(["Complaint type", "Borough", "Agency"])
        with tab1:
            show_breakdown("complaint_type")
        with tab2:
            show_breakdown("borough")
        with tab3:
            show_breakdown("agency")


#  ANALYSIS

def show_task(number, title, chart=None, table=None, text=None, insight= None):
    st.subheader(f"{number}. {title}", anchor=f"task-{number}")
    with st.container(border=True, key=f"card_task{number}"):
        if text is not None:                 
            st.text(f"{text}")
        else:
            if st.button("View data", icon=":material/table:", key=f"button{number}"):
                st.session_state[f"show{number}"] = not st.session_state.get(f"show{number}", False)

        if st.session_state.get(f"show{number}", False):
            if table is not None:
                st.dataframe(table, hide_index=True, key=f"table{number}")
        if chart is not None:
            chart.update_layout(paper_bgcolor="rgba(0,0,0,0)",  
                            plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(chart, key=f"chart{number}")
        if insight is not None:
            st.markdown(f":blue-badge[Key insights] {insight}")


def analysis():
    df = clean_df
    names = [
        "Total request volume",
        "Top 10 complaint categories",
        "Agency workload distribution",
        "Request volume by borough",
        "Monthly request trend",
        "Demand by weekday and hour",
        "recorded request statuses",
        "Descriptive statistics for resolution duration",
        "Median resolution duration by complaint category",
        "Median resolution duration by agency",
        "IQR-based outlier investigation",
        "Resolution-time skewness and distribution",
        "Geographic complaint concentration using valid latitude and longitude",
        "Recorded closure-rate comparision",
        "Categories with high request volume and long resolution duration"
    ]


    # sidebar

    accent = st.get_option("theme.primaryColor")
    text_colour = st.get_option("theme.textColor")
    st.html(f"""<style>
        [data-testid="stSidebar"] a[href^="#task-"] {{
            display: block; padding: 8px 10px; border-radius: 6px; text-decoration: none;
            border: 1px solid rgba(128,128,128,0.35);
            color: {text_colour} !important;}}
        [data-testid="stSidebar"] a[href^="#task-"].on {{
            background: rgba(128,128,128,0.22); border-color: {accent};
            border-right: 5px solid {accent}; font-weight: 700;}}
        </style>""")
    

    st.sidebar.header("Analytic Tasks")
    for number, name in enumerate(names, start=1):
        st.sidebar.markdown(f"[{number}. {name}](#task-{number})")


    st.header("Analyst Task")


    # tasks
    total_req = df["unique_key"].nunique()
    show_task(1, names[0],
              text=f"Total requests  :  {total_req} ")

    top_10_complaint = {
        "complaint_type": [
            "Illegal Parking",
            "Heat/Hot Water",
            "Noise - Residential",
            "Blocked Driveway",
            "Unsanitary Condition",
            "Abandoned Vehicle",
            "Plumbing",
            "Noise - Street/Sidewalk",
            "Paint/Plaster",
            "Street Condition",
        ],
        "requests": [16619, 11830, 8620, 4888, 4373, 2624, 2576, 2359, 2316, 2111]}
    table = pd.DataFrame(top_10_complaint)
    chart = px.bar(table, x = "complaint_type", y = "requests", color = "requests", title = "Top 10 complaint categories")
    chart.update_layout(xaxis_tickangle=-45)
    show_task(2, names[1], chart, table, 
              insight=  "Top 10 complaints account for 58.3% of all 1,00,000 requests with Illegal Parking (16.6%) and Heat/Hot Water (11.8%) alone driving 28.4%.")


    table = pd.read_csv(FOLDER /"agency_workload.csv")
    chart = fig = px.bar(table, x = "agency", y = "percentage" ,  color = "request", hover_data = "request", title = "Agency Workload Distribution", color_continuous_scale= "Tealgrn")
    show_task(3, names[2], chart, table, insight= "Most 311 requests are about street life and housing: NYPD (mainly noise and illegal parking) and HPD (mainly hot water and repairs) together handle 69%, making these the clearest targets for prevention.")


    requests_by_borough = {
        "Brooklyn": 31076,
        "Queens": 23015,
        "Manhattan": 21802,
        "Bronx": 20594,
        "Staten Island": 3513}

    table = pd.DataFrame(
    {
        "borough": list(requests_by_borough.keys()),
        "requests": list(requests_by_borough.values())
    })
    palette = ["#38BDF8", "#4ADE80", "#FBBF24", "#FB7185", "#A78BFA", "#2DD4BF"]
    chart = px.pie(
        table,
        names="borough",
        values="requests",
        title="Request volume by borough",
        color_discrete_sequence=palette)
    chart.update_traces(textposition="inside", textinfo="percent+label")
    show_task(4, names[3], chart, table, 
            insight="Brooklyn and Queens generate 54% of all requests, with Brooklyn alone at 31% needs to be prioritized for field staff and resources.")


    table = pd.DataFrame({"month": {0: "2026-12"}, "request": {0: 100000}})
    chart = chart = px.line(table, x = 'month', y = 'request', markers = True, title = "monthly request trend")
    show_task(5, names[4], chart, table)

    table = pd.read_csv(FOLDER /"wh_demand.csv")
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    colors = ["#38BDF8", "#FBBF24", "#A78BFA", "#34D399", "#FB7185", "#22D3EE", "#F472B6"]
    chart = px.line(
        table.sort_values(["created_weekday", "created_hour"]),
        x="created_hour",
        y="requests",
        color="created_weekday",
        category_orders={"created_weekday": order},
        markers= "o",
        title="Demand by weekday and hour", 
        color_discrete_sequence = colors)
    chart.update_xaxes(dtick=1, title="Hour of day")
    chart.update_yaxes(title="Requests")
    show_task(6, names[5], chart, table, insight = "Demand surges after 6 AM and peaks at 10 AM especially during start of the week")

    
    data = {
    "request_status": ["Closed", "In Progress", "Open", "Assigned", "Pending"],
    "requests": [64041, 31891, 3741, 285, 40],
    "percentage": [64.04, 31.89, 3.74, 0.29, 0.04]}
    table = pd.DataFrame(data)
    chart = px.bar(table, x = "request_status", y = "percentage" ,  color = "requests", hover_data = "requests", title = "Distribution of recorded request statuses")
    show_task(7, names[6], chart, table)


    resolution_stats = {
    "metric": ["count", "mean", "std", "min", "25%", "50%", "75%", "max"],
    "resolution_hours": [64041.0, 14.03198, 19.411437, 0.0, 0.864722, 2.9875, 22.1675, 54.121667],}
    table = pd.DataFrame(resolution_stats)
    chart = px.histogram(clean_df, x = "resolution_hours", title = "resolution hours distribution", color_discrete_sequence=["#035388"])
    show_task(8, names[7],chart, table, insight = "Most of the cases are solved within 3 hrs, long tail of difficult cases drags down overall performance")


    table = pd.read_csv(FOLDER /'mrh_complaint.csv')
    chart = px.line(table.head(10), x ="complaint_type", y = "median_hours", markers = True, title = "median resolution hours by top-10 complaint type", color_discrete_sequence=["#E92845"])
    show_task(9, names[8], chart, table, insight="Housing and street repair complaints take the longest to complete, led by Heat/Hot Water (54 hours) and Street Condition (22 hours), while noise and parking issues are typically closed in under 2 hours.")


    by_agency = {
    "agency": ["HPD", "OOS", "OTI", "DOHMH", "TLC", "DSNY", "DCWP", "DOT", "DPR", "DEP", "DOB", "DHS", "NYPD"],
    "median_hours": [54.121667, 54.121667, 54.121667, 46.955556, 40.743611, 28.972778, 26.163333, 19.386389, 18.166111, 15.980417, 14.571389, 6.138889, 1.33875],
    "cases": [8586, 12, 1, 381, 159, 5387, 180, 3581, 715, 2960, 982, 2379, 38718]}
    table = pd.DataFrame(by_agency)
    chart = px.line(by_agency, x ="agency", y = "median_hours", markers = True, title = "median resolution hours by agency")
    show_task(10,names[9], chart, table)


    iqr_summary = {
    "column": ["resolution_hours", "latitude", "longitude", "created_hour"],
    "q1": [0.898333, 40.671765, -73.968595, 9.0],
    "q2_median": [3.045833, 40.730442, -73.928754, 13.0],
    "q3": [22.1675, 40.815397, -73.882316, 18.0],
    "iqr": [21.269167, 0.143632, 0.086279, 9.0],
    "lower_fence": [-31.005417, 40.456316, -74.098014, -4.5],
    "upper_fence": [54.07125, 41.030845, -73.752897, 31.5],
    "outliers": [8064, 0, 4295, 0],
    "outliers_pct": [12.591933, 0.0, 4.295, 0.0]}

    table = pd.DataFrame(iqr_summary)
    chart = None
    show_task(11, names[10],chart,table)

    table = cap
    chart = px.box(
        cap,
        x="resolution_hours",
        points="outliers",
        title= 'box_plot',
        color_discrete_sequence=["#43CFE7"])
    show_task(11.1, names[10], chart, table, text = "Before Capping")

    table = cap
    chart = px.box(
        cap,
        x="longitude",
        points="outliers",
        title= 'box_plot',
        color_discrete_sequence=["#43CFE7"])
    show_task(11.2, names[10], chart, table, text = "Before Capping")

    table = clean_df
    chart = px.box(
        clean_df,
        x="longitude",
        points="outliers",
        title= 'box_plot',
        color_discrete_sequence=px.colors.qualitative.Set2)
    show_task(11.3, names[10], chart, table, text = "After Capping")

    table = clean_df
    chart = px.box(
            clean_df,
            x="longitude",
            points="outliers",
            title= 'box_plot',
            color_discrete_sequence=px.colors.qualitative.Set2)
    show_task(11.4, names[10], chart, table, text = "After Capping")

    resolution_metrics= {
    "metrics": ["mean", "median", "iqr", "skewness", "kurtosis"],
    "value": [18.21, 3.05, 21.27, 2.27, 5.44]}
    table = pd.DataFrame(resolution_metrics)
    chart = None
    show_task(12, names[11], chart, table)

    table = cap
    s = cap["resolution_hours"].dropna()
    mean_val = s.mean()
    median_val = s.median()
    skew_val = s.skew()
    kurt_val = s.kurt()
    chart = px.histogram(
        s,
        x="resolution_hours",
        nbins=80,
        marginal="box")
    chart.update_traces(
        marker_line_color="#0D90DB",
        marker_line_width=0.8
    )
    chart.add_annotation(
        xref="paper", yref="paper", x=0.98, y=0.88,
        text=f"Skewness: {skew_val:.2f}<br>Kurtosis: {kurt_val:.2f}",
        showarrow=False,
        align="left",
        borderwidth=1)
    show_task(12.1, names[11], chart, table, insight="The typical request takes about 3 hours, but a long tail of slow cases (skewness 2.27) pulls the average to 18, so the median is the fairer performance measure.")


    table = raw_df
    chart = geo_sample = table.sample(n=min(5000, len(table)), random_state=1)
    palette = ["#21B2F0", "#1AD860", "#FBBF24", "#E92845", "#6F4AE0", "#19CCB4"]
    chart = px.scatter_map(
        geo_sample,
        lat="latitude",
        lon="longitude",
        color = "borough",
        color_discrete_sequence = palette,
        hover_name="complaint_type",
        hover_data={"agency": True, "borough": True},
        center={"lat": 40.7128, "lon": -74.0060}, 
        zoom=9.5,
        opacity=0.4,                               
        size_max=4,
        height=700,
        map_style="carto-positron",
        title="NYC311 requests by location")
    chart.update_traces(marker=dict(size=4))
    chart.update_layout(
        margin=dict(l=0, r=0, t=50, b=0),
        legend=dict(title="Borough", itemsizing="constant")
    )
    show_task(13, names[12], chart, table, text = "sample size = 5000", insight = "requests are more concentrated in Manhattan, followed by western Bronx")


    borough_closure_rate = {
        "borough": ["Queens", "Brooklyn", "Staten Island", "Manhattan", "Bronx"],
        "total": [23015, 31076, 3513, 21802, 20594],
        "closed": [16005, 20753, 2274, 13615, 11394],
        "closure_rate": [69.54, 66.78, 64.73, 62.45, 55.33]
    }
    table = pd.DataFrame(borough_closure_rate)
    chart = px.bar(
        table,
        x="borough",
        y="closure_rate",
        text="closure_rate",
        hover_data=["total", "closed"],
        title="Closure rate by borough",
        color_discrete_sequence=["#0D9488"])
    chart.update_traces(texttemplate="%{text}%", textposition="outside")
    chart.update_xaxes(title="Closure rate (%)")
    chart.update_yaxes(title="Borough")
    show_task(14, names[13], chart, table)


    agency_closure_rate = {
        "agency": ["NYPD", "DHS", "DSNY", "DEP", "DOT", "DOB", "DPR", "HPD", "DCWP", "OTI", "DOHMH", "TLC", "OOS", "EDC"],
        "total": [39110, 2498, 7208, 5098, 6865, 2939, 2271, 29745, 671, 5, 2207, 1137, 121, 125],
        "closed": [38718, 2379, 5387, 2960, 3581, 982, 715, 8586, 180, 1, 381, 159, 12, 0],
        "closure_rate": [99.0, 95.24, 74.74, 58.06, 52.16, 33.41, 31.48, 28.87, 26.83, 20.0, 17.26, 13.98, 9.92, 0.0],
    } 
    table = pd.DataFrame(agency_closure_rate)
    chart = px.bar(
        table,
        x="closure_rate",
        y="agency",
        orientation="h",
        text="closure_rate",
        hover_data=["total", "closed"],
        title="Closure rate by agency",
        color = 'closure_rate',
        color_continuous_scale= px.colors.sequential.Plasma
    )
    chart.update_traces(texttemplate="%{text}%", textposition="outside")
    chart.update_xaxes(title="Closure rate (%)")
    chart.update_yaxes(title="Agency")   
    show_task(14.1, names[13], chart, table, insight = "NYPD closes 99% of their requests while OOS closes only 9% which could be majorly driven by long resolution hours")



    table = pd.read_csv(FOLDER /"hrrh.csv")
    chart = px.scatter(
        table,
        x="requests",
        y="median_hours",
        color="group",
        color_discrete_map={"High volume + long resolution": "crimson", "Other": "blue"},
        hover_name="complaint_type",
        title="Complaint types: request volume vs median resolution hours"
    )
    high_req = table["requests"].quantile(0.75)
    high_hours = table["median_hours"].quantile(0.75)
    chart.add_vline(x=high_req, line_dash="dash", line_color="gray")
    chart.add_hline(y=high_hours, line_dash="dash", line_color="gray")
    chart.update_xaxes(title="Number of requests")
    chart.update_yaxes(title="Median resolution hours")
    show_task(15, names[14], chart, table, insight = "Housing repairs take the most time to resolve and are the most recorded request")


# INSIGHTS

st.html("""<style>
[class*="st-key-card_info"] [data-testid="stMetricValue"],
[class*="st-key-card_info"] [data-testid="stMetricValue"] * {
    font-weight: 500 !important;
    font-size: 1.3rem !important;
}
</style>""")

accent = st.get_option("theme.primaryColor")
text_colour = st.get_option("theme.textColor")
st.html(f"""<style>
        [data-testid="stSidebar"] a[href^="#section-"] {{
            display: block; padding: 8px 10px; border-radius: 6px; text-decoration: none;
            border: 1px solid rgba(128,128,128,0.35);
            color: {text_colour} !important;}}
        [data-testid="stSidebar"] a[href^="#section-"].on {{
            background: rgba(128,128,128,0.22); border-color: {accent};
            border-right: 5px solid {accent}; font-weight: 700;}}
        </style>""")


def insights():
    st.sidebar.header("Sections")
    st.sidebar.markdown("[Project Overview](#section-1)")
    st.sidebar.markdown("[Key Insights](#section-2)")
    st.sidebar.markdown("[Limitations and Future Perspectives](#section-3)")


    st.title("Project Summary and Key Insights")

    #  SEGMENT 1: PROJECT OVERVIEW
    st.header("📋 Project Overview")

    col1, col2, col3 = st.columns(3)
    with col1.container(border=True, key="card_info1"):
        st.metric("Dataset", "NYC311 Service Requests")
    with col2.container(border=True, key="card_info2"):
        st.metric("Requests analysed", "100,000")
    with col3.container(border=True, key="card_info3"):
        st.metric("Total columns", "18")        

    st.subheader("Executive Summary")
    with st.container(border=True, key="card_summary"):
        st.markdown("""
    This project, **Urban Pulse**, studies NYC311 service request data to understand
    public service demand and their resolution.

    The data was cleaned and prepared by handling missing values, duplicates, impossible values, capping outliers and
    creating calculated time fields. It was then queried and analysed using **SQL and
    Python**, and presented through **Plotly** charts in an interactive **Streamlit** dashboard.

    The study covers **15 analytic tasks** in five areas:
    - **Demand:** request volume, complaint categories, agencies and boroughs
    - **Time patterns:** monthly trends and demand by weekday and hour
    - **Resolution performance:** request status, closure rates and resolution duration
    - **Statistical analysis:** descriptive statistics, skewness and IQR-based outlier checks
    - **Spatial and priority analysis:** geographic concentration and high request volume, slow-to-resolve categories
    """)

    st.subheader("Data Quality Report")
    tab1, tab2 = st.tabs(["Before cleaning", "After cleaning"])
    with tab1:
        st.dataframe(pd.read_csv(FOLDER /"data_quality_before.csv"), hide_index=True)
    with tab2:
        st.dataframe(pd.read_csv(FOLDER /"data_quality_after.csv"), hide_index=True)

    st.divider()

    # SEGMENT 2: KEY INSIGHTS
    st.header("💡 Key Insights")
    st.markdown("""

    🏛️ **Workload is highly concentrated:** NYPD and HPD receive 69% of requests.
    
    🚓 **NYPD(noise, illegal parking, blocked driveways, abandoned vehicles) flatters the city average:** it closes 99% of requests, but the requests are typically resolved within 2 hours.

    🚗 **Parking, driveways and noise dominate:** they should be targeted for prevention and enforcement at repeat locations.

    🏠 **Housing is the biggest backlog:** HDP closes only 28 % of the requests mainly drive by high request volume and long resolution hours needs review of HDP staffing and case follow-up.

    🔥 **Heat and hot water is the most urgent service gap:** high volume and a 54 hrs resolution duration especially ahead of winter.

    ⏰ **Demand peaks in the morning:** requests surge after 6 AM to 10 AM (peak) especially during Monday and Tuesdays. 

    ⏳ **Unfinished work is mostly "In Progress":** 89% of unclosed requests, which need immediate follow-ups.

    📉 **Averages mislead:** the typical request takes 3 hours, but slow cases push the average far higher, median is the better measure for analysis.

    📍 **Complaints cluster most tightly in Manhattan**, the western Bronx and northern-to-central Brooklyn, while Queens is more spread out and Staten Island is sparse.

    🎯 **Bronx is underserved:** Bronx only closes 55% of the cases while the request volume accounts 28%. HPD's most requsts are concentrated in bronx andso, it should be reinforced with staffs and resources.

    🏙️ OOS, TLC, OTI has the lowest closure rate though they have low request volume, having high resolution duration it needs more staffing and follow-ups.
    """)

    st.divider()

    # SEGMENT 3: LIMITATIONS AND FUTURE SCOPE 
    st.header("🧭 Limitations and Future Perspectives")

    left, right = st.columns(2)
    with left.container(border=True, key="card_limits"):
        st.subheader("⚠️ Limitations")
        st.markdown("""
    🔸 Many records have no resolution duration, so duration results cover only part of the data

    🔸 Capping outliers can understate very long delays

    🔸 Dataset changes over time, results depend on the extraction date and selected sample.

    🔸 A closed status does not confirm that the problem was solved

    🔸 The data shows reported problems, not every problem that occurs
    """)
    with right.container(border=True, key="card_future"):
        st.subheader("🚀 Future Perspectives")
        st.markdown("""
    🔹 Forecast request demand to support staff planning

    🔹 Predict requests at risk of exceeding 72 hours

    🔹 Compare boroughs using requests per 1,000 residents

    🔹 Add weather and season data to explain demand changes

    🔹 Connect to live data for real-time monitoring
    """)

# PAGES
pages = [
    st.Page(dashboard, title="Dashboard"),
    st.Page(analysis, title="Analysis"),
    st.Page(insights, title="Key Insights"),
]
current_page = st.navigation(pages, position="hidden")

with st.container(border=True, key="card_top"):
    bar = st.columns([2, 1, 1, 1, 2], vertical_alignment="center")
    bar[0].markdown("**:material/location_city: Urban Pulse**")
    bar[1].page_link(pages[0])
    bar[2].page_link(pages[1])
    bar[3].page_link(pages[2])

logo, name = st.sidebar.columns([1, 3], vertical_alignment="center")
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] h2 {
        color: #38BDF8;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    """
    <style>
    div.stButton > button[kind="primary"] {
        background-color: #38BDF8;
        color: #0F172A;
        border: none;
        font-weight: 600;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #7DD3FC;
        color: #0F172A;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
logo.image("logo.svg", width=33)
name.subheader("NYC 311 service requests")

current_page.run()
