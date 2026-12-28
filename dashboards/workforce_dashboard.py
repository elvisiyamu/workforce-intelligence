# ==================================================
# WORKFORCE INTELLIGENCE PROJECT
# 07 - Interactive Workforce Dashboard
# ==================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from io import BytesIO
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import requests
import os

# ==================================================
# 11.9.2 - Dashboard Configuration
# ==================================================

st.set_page_config(
    page_title="Workforce Intelligence Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)# ==================================================
# 11.10.3 - Professional Dashboard Styling
# ==================================================

st.markdown("""
<style>

/* Professional KPI cards */
[data-testid="stMetric"] {
    background-color: #142238;
    border: 1px solid #334155;
    border-top: 3px solid #38BDF8;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

/* KPI labels */
[data-testid="stMetricLabel"] {
    color: #CBD5E1;
    font-weight: 500;
}

/* KPI values */
[data-testid="stMetricValue"] {
    color: #38BDF8;
    font-weight: 700;
    font-size: 28px;
}

/* Dashboard headings */
h1 {
    color: #F1F5F9;
    font-weight: 800;
}

h2 {
    color: #38BDF8;
    font-weight: 700;
}

h3 {
    color: #E2E8F0;
}

/* Sidebar styling */
[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

/* Chart containers */
[data-testid="stPlotlyChart"] {
    background-color: #142238;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 12px;
}
/* High-risk and employee departure indicators */
[data-testid="stMetric"]:has([data-testid="stMetricLabel"] [title="High Risk"]),
[data-testid="stMetric"]:has([data-testid="stMetricLabel"] [title="Employee Leavers"]) {
    border-top-color: #FB7185;
}

[data-testid="stMetric"]:has([title="High Risk"]) [data-testid="stMetricValue"],
[data-testid="stMetric"]:has([title="Employee Leavers"]) [data-testid="stMetricValue"] {
    color: #FB7185;
}

/* Medium-risk indicators */
[data-testid="stMetric"]:has([title="Medium Risk"]) {
    border-top-color: #FBBF24;
}

[data-testid="stMetric"]:has([title="Medium Risk"]) [data-testid="stMetricValue"] {
    color: #FBBF24;
}

/* Positive performance indicators */
[data-testid="stMetric"]:has([title="Low Risk"]),
[data-testid="stMetric"]:has([title="Retention Rate"]),
[data-testid="stMetric"]:has([title="Active Employees"]) {
    border-top-color: #34D399;
}

[data-testid="stMetric"]:has([title="Low Risk"]) [data-testid="stMetricValue"],
[data-testid="stMetric"]:has([title="Retention Rate"]) [data-testid="stMetricValue"],
[data-testid="stMetric"]:has([title="Active Employees"]) [data-testid="stMetricValue"] {
    color: #34D399;
}
</style>
""", unsafe_allow_html=True)

# Define project directories
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "exports" / "csv"

# Dashboard heading
st.title("Workforce Intelligence Dashboard")

st.markdown(
    "### Workforce Performance and Strategic Insights | 2025"
)

st.markdown(
    "An interactive management dashboard for monitoring "
    "workforce performance, payroll expenditure, employee "
    "turnover, absence and departmental risk."
)

st.divider()

# 11.10.2 - Professional Sidebar Navigation
st.markdown("""
<style>

[data-testid="stSidebar"] {
    background-color: #142238;
    border-right: 1px solid #334155;
}

[data-testid="stSidebar"] 
div[role="radiogroup"] {
    gap: 8px;
}

[data-testid="stSidebar"] 
div[role="radiogroup"] label {
    padding: 10px 12px;
    border-radius: 8px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] 
div[role="radiogroup"] label:hover {
    background-color: #203E59;
}

[data-testid="stSidebar"] 
div[role="radiogroup"] label:has(input:checked) {
    background-color: #203E59;
    border-left: 3px solid #38BDF8;
}

</style>
""", unsafe_allow_html=True)
st.sidebar.title("Workforce Intelligence")

st.sidebar.caption("Management Dashboard | 2025")

st.sidebar.divider()

navigation_icons = {
    "Executive Overview": "📊",
    "Workforce Performance": "👥",
    "Payroll & Financial Analysis": "💷",
    "Absence & Sickness Analysis": "📅",
    "Workforce Risk Intelligence": "🛡️"
}

selected_page = st.sidebar.radio(
    "DASHBOARD NAVIGATION",
    list(navigation_icons.keys()),
    format_func=lambda page: (
        f"{navigation_icons[page]}  {page}"
    )
)

st.sidebar.divider()

st.sidebar.markdown("**REPORTING PERIOD**")

st.sidebar.caption("January – December 2025")

st.sidebar.divider()

st.sidebar.caption(
    "Supporting evidence-based management decisions."
)



# ==================================================
# 11.9.3 - Dashboard Data Loading
# ==================================================

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

def fetch_api_data(endpoint):
    response = requests.get(
        f"{API_BASE_URL}{endpoint}",
        timeout=30
    )

    response.raise_for_status()

    return pd.DataFrame(response.json())


@st.cache_data(ttl=60)
def load_data():
    datasets = {
        "executive_kpis": fetch_api_data("/api/kpis"),

        "department_performance": fetch_api_data(
            "/api/departments"
        ),

        "monthly_workforce": fetch_api_data(
            "/api/workforce"
        ),

        "monthly_payroll": fetch_api_data(
            "/api/payroll"
        ),

        "monthly_absence": fetch_api_data(
            "/api/absence"
        ),

        "workforce_risk": fetch_api_data(
            "/api/risk"
        )
    }

    return datasets


# Load reporting datasets
try:

    datasets = load_data()

    executive_kpis = datasets["executive_kpis"]
    department_performance = datasets["department_performance"]
    monthly_workforce = datasets["monthly_workforce"]
    monthly_payroll = datasets["monthly_payroll"]
    monthly_absence = datasets["monthly_absence"]
    workforce_risk = datasets["workforce_risk"]


except Exception as error:

    st.error(f"Data loading failed: {error}")
    st.stop()




    # ==================================================
# 11.9.4 - Executive KPI Cards
# ==================================================


if selected_page == 'Executive Overview':
    st.divider()

    st.header("Executive Workforce Overview")

    st.caption(
        "Key workforce, financial and operational "
        "performance indicators for 2025."
    )

    # Extract executive KPI values
    kpi = executive_kpis.iloc[0]

    # ==================================================
    # Workforce Performance KPIs
    # ==================================================

    st.subheader("Workforce Performance")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Employees",
        f"{kpi['total_employees']:,.0f}"
    )

    col2.metric(
        "Active Employees",
        f"{kpi['active_employees']:,.0f}"
    )

    col3.metric(
        "Employee Leavers",
        f"{kpi['total_leavers']:,.0f}"
    )

    col4.metric(
        "Turnover Rate",
        f"{kpi['turnover_rate']:.2f}%"
    )

    col5.metric(
        "Retention Rate",
        f"{kpi['retention_rate']:.2f}%"
    )

    # ==================================================
    # Financial Performance KPIs
    # ==================================================

    st.subheader("Financial Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Annual Gross Payroll",
        f"£{kpi['annual_gross_payroll'] / 1_000_000:.2f}M"
    )

    col2.metric(
        "Annual Net Payroll",
        f"£{kpi['annual_net_payroll'] / 1_000_000:.2f}M"
    )

    col3.metric(
        "Annual Overtime",
        f"£{kpi['annual_overtime_pay'] / 1_000_000:.2f}M"
    )

    col4.metric(
        "Overtime Share",
        f"{kpi['overtime_percentage']:.2f}%"
    )

    # ==================================================
    # Absence and Sickness KPIs
    # ==================================================

    st.subheader("Absence and Sickness Performance")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Absence Records",
        f"{kpi['total_absence_records']:,.0f}"
    )

    col2.metric(
        "Total Absence Days",
        f"{kpi['total_absence_days']:,.0f}"
    )

    col3.metric(
        "Sickness Records",
        f"{kpi['sickness_records']:,.0f}"
    )

    col4.metric(
        "Total Sickness Days",
        f"{kpi['total_sickness_days']:,.0f}"
    )

    col5.metric(
        "Sickness Share",
        f"{kpi['sickness_share_of_absence']:.2f}%"
    )

    # ==================================================
    # Departmental Risk KPIs
    # ==================================================

    st.subheader("Departmental Risk Overview")

    total_departments = len(workforce_risk)

    high_risk = (
        workforce_risk["risk_category"] == "High Risk"
    ).sum()

    medium_risk = (
        workforce_risk["risk_category"] == "Medium Risk"
    ).sum()

    low_risk = (
        workforce_risk["risk_category"] == "Low Risk"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    def risk_card(column, label, value, colour):
        column.markdown(
            f"""
            <div style="
                background: #142238;
                border: 1px solid #334155;
                border-top: 3px solid {colour};
                border-radius: 10px;
                padding: 18px;
                min-height: 100px;
            ">
                <div style="
                    color: #F1F5F9;
                    font-size: 14px;
                    font-weight: 600;
                ">
                    {label}
                </div>
                <div style="
                    color: {colour};
                    font-size: 30px;
                    font-weight: 700;
                    margin-top: 8px;
                ">
                    {value}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    risk_card(col1, "Total Departments",
              total_departments, "#38BDF8")

    risk_card(col2, "High Risk",
              high_risk, "#F87171")

    risk_card(col3, "Medium Risk",
              medium_risk, "#FBBF24")

    risk_card(col4, "Low Risk",
              low_risk, "#34D399")

    st.divider()

    


    # ==================================================
    # 11.9.5 - Interactive Workforce Charts
    # ==================================================


if selected_page == 'Workforce Performance':
    st.header("Workforce Trends and Performance")


        # --------------------------------------------------
    # 11.9.5.1 - Interactive Workforce Headcount Trend
    # --------------------------------------------------

    import plotly.express as px
    import plotly.graph_objects as go

    # Sort workforce data chronologically
    workforce_trend = monthly_workforce.sort_values(
        "month_number"
    ).copy()

    # Create interactive line chart
    fig_headcount = go.Figure()

    fig_headcount.add_trace(
        go.Scatter(
            x=workforce_trend["month_name"],
            y=workforce_trend["opening_headcount"],
            mode="lines+markers",
            name="Opening Headcount",
            line=dict(color="#2563EB", width=3)
        )
    )

    fig_headcount.add_trace(
        go.Scatter(
            x=workforce_trend["month_name"],
            y=workforce_trend["closing_headcount"],
            mode="lines+markers",
            name="Closing Headcount",
            line=dict(color="#EF4444", width=3)
        )
    )

    # Configure chart appearance
    fig_headcount.update_layout(
        title="Monthly Workforce Headcount Trend - 2025",
        xaxis_title="Month",
        yaxis_title="Number of Employees",
        hovermode="x unified",
        template="plotly_dark",
        height=450,
        legend=dict(orientation="h")
    )

    # Display interactive chart
    st.plotly_chart(
        fig_headcount,
        use_container_width=True
    )

    st.caption(
        "Source: Workforce Intelligence Database | 2025"
    )

    # --------------------------------------------------
    # 11.9.5.2 - Interactive Departmental Turnover
    # --------------------------------------------------

    # Sort departments by turnover rate
    turnover_data = department_performance.sort_values(
        "turnover_rate",
        ascending=True
    ).copy()

    # Calculate average departmental turnover
    average_turnover = turnover_data["turnover_rate"].mean()

    # Assign performance colours
    turnover_data["colour"] = turnover_data[
        "turnover_rate"
    ].apply(
        lambda rate: "#EF4444"
        if rate > average_turnover
        else "#2563EB"
    )

    # Create interactive horizontal bar chart
    fig_turnover = go.Figure()

    fig_turnover.add_trace(
        go.Bar(
            x=turnover_data["turnover_rate"],
            y=turnover_data["department_name"],
            orientation="h",
            marker_color=turnover_data["colour"],
            text=turnover_data["turnover_rate"].apply(
                lambda rate: f"{rate:.2f}%"
            ),
            textposition="outside",
            cliponaxis=False,
            hovertemplate=(
                "Department: %{y}<br>"
                "Turnover Rate: %{x:.2f}%"
                "<extra></extra>"
            )
        )
    )

    # Add average turnover reference line
    fig_turnover.add_vline(
        x=average_turnover,
        line_dash="dash",
        line_color="#F59E0B",
        annotation_text=f"Average: {average_turnover:.2f}%",
        annotation_position="top right"
    )

    # Configure chart appearance
    fig_turnover.update_layout(
        title="Departmental Employee Turnover Rate - 2025",
        xaxis_title="Employee Turnover Rate (%)",
        yaxis_title="Department",
        template="plotly_dark",
        height=500,
        showlegend=False,
        margin=dict(l=20, r=80, t=80, b=40)
    )

    fig_turnover.update_xaxes(
        ticksuffix="%",
        range=[
            0,
            turnover_data["turnover_rate"].max() * 1.2
        ]
    )

    # Display interactive chart
    st.plotly_chart(
        fig_turnover,
        use_container_width=True
    )

    st.caption(
        "Red indicates above-average departmental turnover. "
        "Blue indicates turnover at or below the average."
    )

    # --------------------------------------------------
    # 11.9.5.3 - Interactive Recruitment and Leavers
    # --------------------------------------------------

    # Prepare recruitment and leavers data
    recruitment_data = monthly_workforce.sort_values(
        "month_number"
    ).copy()

    # Create interactive grouped bar chart
    fig_recruitment = go.Figure()

    # Add new hires
    fig_recruitment.add_trace(
        go.Bar(
            x=recruitment_data["month_name"],
            y=recruitment_data["new_hires"],
            name="New Hires",
            marker_color="#22C55E",
            text=recruitment_data["new_hires"],
            textposition="outside"
        )
    )

    # Add employee leavers
    fig_recruitment.add_trace(
        go.Bar(
            x=recruitment_data["month_name"],
            y=recruitment_data["total_leavers"],
            name="Employee Leavers",
            marker_color="#EF4444",
            text=recruitment_data["total_leavers"],
            textposition="outside"
        )
    )

    # Configure chart appearance
    fig_recruitment.update_layout(
        title="Monthly Recruitment and Employee Leavers - 2025",
        xaxis_title="Month",
        yaxis_title="Number of Employees",
        barmode="group",
        hovermode="x unified",
        template="plotly_dark",
        height=450,
        legend=dict(orientation="h"),
        bargap=0.25
    )

    fig_recruitment.update_yaxes(
        rangemode="tozero",
        dtick=1
    )

    # Display interactive chart
    st.plotly_chart(
        fig_recruitment,
        use_container_width=True
    )

    st.caption(
        "Comparison of monthly recruitment and employee "
        "departures to support workforce capacity planning."
    )

    # ==========================================================
    # 11.9.5.4 Interactive Monthly Turnover Trend
    # ==========================================================

    turnover_trend = monthly_workforce.sort_values(
        "month_number"
    ).copy()

    fig_monthly_turnover = px.line(
        turnover_trend,
        x="month_name",
        y="monthly_turnover_rate",
        markers=True,
        title="Monthly Employee Turnover Trend - 2025",
        labels={
            "month_name": "Month",
            "monthly_turnover_rate": "Employee Turnover Rate (%)"
        }
    )

    fig_monthly_turnover.update_traces(
        line=dict(
            color="#F59E0B",
            width=3
        ),
        marker=dict(size=9),
        hovertemplate=(
            "Month: %{x}<br>"
            "Turnover Rate: %{y:.2f}%"
            "<extra></extra>"
        )
    )

    fig_monthly_turnover.update_layout(
        template="plotly_dark",
        height=450,
        xaxis_title="Month",
        yaxis_title="Employee Turnover Rate (%)",
        hovermode="x unified"
    )

    fig_monthly_turnover.update_yaxes(
        ticksuffix="%",
        rangemode="tozero"
    )

    st.plotly_chart(
        fig_monthly_turnover,
        use_container_width=True
    )

    st.caption(
        "Monthly employee turnover trends support "
        "early identification of workforce retention "
        "and staffing pressures."
    )

    # ==========================================================
    # 11.9.6 Financial Performance and Payroll Analysis
    # ==========================================================


if selected_page == 'Payroll & Financial Analysis':
    st.divider()

    st.header("Financial Performance and Payroll Analysis")

    st.markdown(
        "Monitoring payroll expenditure, overtime costs "
        "and departmental financial performance to support "
        "effective workforce budgeting and cost control."
    )

   

    

        # ==========================================================
    # 11.9.6.2 Interactive Monthly Payroll Expenditure
    # ==========================================================

    payroll_trend = monthly_payroll.sort_values(
        "month_number"
    ).copy()

    fig_payroll = px.line(
        payroll_trend,
        x="month_name",
        y=[
            "total_gross_pay",
            "total_net_pay",
            "total_basic_salary"
        ],
        markers=True,
        title="Monthly Payroll Expenditure - 2025",
        labels={
            "month_name": "Month",
            "value": "Payroll Expenditure (£)",
            "variable": "Payroll Category"
        },
        color_discrete_sequence=[
            "#3B82F6",
            "#22C55E",
            "#F59E0B"
        ]
    )

    # Improve legend names

    payroll_labels = {
        "total_gross_pay": "Gross Payroll",
        "total_net_pay": "Net Payroll",
        "total_basic_salary": "Basic Salary"
    }

    fig_payroll.for_each_trace(
        lambda trace: trace.update(
            name=payroll_labels.get(
                trace.name, trace.name
            )
        )
    )

    # Format chart appearance

    fig_payroll.update_traces(
        line=dict(width=3),
        marker=dict(size=8),
        hovertemplate=(
            "Month: %{x}<br>"
            "Expenditure: £%{y:,.2f}"
            "<extra>%{fullData.name}</extra>"
        )
    )

    fig_payroll.update_layout(
        template="plotly_dark",
        height=450,
        hovermode="x unified",
        legend_title_text="Payroll Category",
        xaxis_title="Month",
        yaxis_title="Payroll Expenditure (£)"
    )

    fig_payroll.update_yaxes(
        tickprefix="£",
        tickformat=",.0f"
    )

    st.plotly_chart(
        fig_payroll,
        use_container_width=True
    )

    st.caption(
        "Monthly gross payroll, net payroll and basic "
        "salary expenditure trends support financial "
        "monitoring, budgeting and workforce cost control."
    )

    # ==========================================================
    # 11.9.6.3 Interactive Monthly Overtime Expenditure
    # ==========================================================

    overtime_trend = monthly_payroll.sort_values(
        "month_number"
    ).copy()

    # Calculate average monthly overtime expenditure

    average_overtime = overtime_trend[
        "total_overtime_pay"
    ].mean()

    # Classify overtime expenditure

    overtime_trend["overtime_status"] = (
        overtime_trend["total_overtime_pay"].apply(
            lambda value: "Above Average"
            if value > average_overtime
            else "At or Below Average"
        )
    )

    # Create interactive bar chart

    fig_overtime = px.bar(
        overtime_trend,
        x="month_name",
        y="total_overtime_pay",
        color="overtime_status",
        title="Monthly Overtime Expenditure - 2025",
        labels={
            "month_name": "Month",
            "total_overtime_pay": "Overtime Expenditure (£)",
            "overtime_status": "Expenditure Status"
        },
        color_discrete_map={
            "Above Average": "#EF4444",
            "At or Below Average": "#3B82F6"
        },
        category_orders={
            "month_name": overtime_trend[
                "month_name"
            ].tolist()
        }
    )

    # Add average expenditure benchmark

    fig_overtime.add_hline(
        y=average_overtime,
        line_dash="dash",
        line_color="#F59E0B",
        line_width=2,
        annotation_text=(
            f"Average: £{average_overtime:,.2f}"
        ),
        annotation_position="top left"
    )

    # Format chart

    fig_overtime.update_traces(
        hovertemplate=(
            "Month: %{x}<br>"
            "Overtime: £%{y:,.2f}"
            "<extra></extra>"
        )
    )

    fig_overtime.update_layout(
        template="plotly_dark",
        height=450,
        xaxis_title="Month",
        yaxis_title="Overtime Expenditure (£)",
        legend_title_text="Expenditure Status",
        bargap=0.25
    )

    fig_overtime.update_yaxes(
        tickprefix="£",
        tickformat=",.0f",
        rangemode="tozero"
    )

    st.plotly_chart(
        fig_overtime,
        use_container_width=True
    )

    st.caption(
        "Red indicates above-average monthly overtime "
        "expenditure. Blue indicates expenditure at or "
        "below the annual monthly average."
    )

    # ==========================================================
    # 11.9.6.4 Interactive Departmental Payroll Comparison
    # ==========================================================

    department_payroll = department_performance.sort_values(
        "annual_gross_payroll",
        ascending=False
    ).copy()

    fig_department_payroll = px.bar(
        department_payroll,
        x="department_name",
        y=[
            "annual_gross_payroll",
            "annual_net_payroll",
            "annual_overtime_pay"
        ],
        barmode="group",
        title="Departmental Payroll Comparison - 2025",
        labels={
            "department_name": "Department",
            "value": "Payroll Expenditure (£)",
            "variable": "Payroll Category"
        },
        color_discrete_sequence=[
            "#3B82F6",
            "#22C55E",
            "#F59E0B"
        ],
        category_orders={
            "department_name": department_payroll[
                "department_name"
            ].tolist()
        }
    )

    # Rename legend categories

    payroll_labels = {
        "annual_gross_payroll": "Gross Payroll",
        "annual_net_payroll": "Net Payroll",
        "annual_overtime_pay": "Overtime Pay"
    }

    fig_department_payroll.for_each_trace(
        lambda trace: trace.update(
            name=payroll_labels.get(
                trace.name,
                trace.name
            ),
            hovertemplate=(
                "Department: %{x}<br>"
                "Expenditure: £%{y:,.2f}"
                "<extra>%{fullData.name}</extra>"
            )
        )
    )

    # Format chart

    fig_department_payroll.update_layout(
        template="plotly_dark",
        height=550,
        xaxis_title="Department",
        yaxis_title="Payroll Expenditure (£)",
        legend_title_text="Payroll Category",
        bargap=0.25
    )

    fig_department_payroll.update_xaxes(
        tickangle=-30
    )

    fig_department_payroll.update_yaxes(
        tickprefix="£",
        tickformat=",.0f",
        rangemode="tozero"
    )

    st.plotly_chart(
        fig_department_payroll,
        use_container_width=True
    )

    st.caption(
        "Comparison of departmental gross payroll, "
        "net payroll and overtime expenditure to support "
        "financial planning, resource allocation and "
        "workforce cost management."
    )

    # ==========================================================
    # 11.9.6.5 Interactive Overtime Percentage Analysis
    # ==========================================================

    department_overtime = department_performance.copy()

    # Calculate organisational overtime benchmark

    overtime_benchmark = (
        department_overtime["annual_overtime_pay"].sum()
        / department_overtime["annual_gross_payroll"].sum()
    ) * 100

    # Calculate departmental overtime percentage

    department_overtime["overtime_share"] = (
        department_overtime["annual_overtime_pay"]
        / department_overtime["annual_gross_payroll"]
    ) * 100

    # Classify departmental overtime performance

    department_overtime["overtime_status"] = (
        department_overtime["overtime_share"].apply(
            lambda value: "Above Benchmark"
            if value > overtime_benchmark
            else "At or Below Benchmark"
        )
    )

    # Sort departments

    department_overtime = department_overtime.sort_values(
        "overtime_share",
        ascending=True
    )

    # Create interactive chart

    fig_overtime_percentage = px.bar(
        department_overtime,
        x="overtime_share",
        y="department_name",
        orientation="h",
        color="overtime_status",
        text="overtime_share",
        title="Departmental Overtime Percentage - 2025",
        color_discrete_map={
            "Above Benchmark": "#EF4444",
            "At or Below Benchmark": "#3B82F6"
        },
        labels={
            "overtime_share": "Overtime Percentage (%)",
            "department_name": "Department",
            "overtime_status": "Overtime Classification"
        },
        category_orders={
            "department_name":
                department_overtime["department_name"].tolist()
        }
    )

    # Add organisational benchmark

    fig_overtime_percentage.add_vline(
        x=overtime_benchmark,
        line_dash="dash",
        line_color="#FACC15",
        line_width=2,
        annotation_text=(
            f"Benchmark: {overtime_benchmark:.2f}%"
        ),
        annotation_position="top right"
    )

    # Format chart labels

    fig_overtime_percentage.update_traces(
        texttemplate="%{x:.2f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "Department: %{y}<br>"
            "Overtime Share: %{x:.2f}%"
            "<extra></extra>"
        )
    )

    # Format chart layout

    fig_overtime_percentage.update_layout(
        template="plotly_dark",
        height=550,
        xaxis_title="Overtime Percentage (%)",
        yaxis_title="Department",
        showlegend=False,
        xaxis=dict(
            ticksuffix="%",
            range=[
                0,
                max(
                    department_overtime["overtime_share"].max(),
                    overtime_benchmark
                ) * 1.20
            ]
        )
    )

    # Display chart

    st.plotly_chart(
        fig_overtime_percentage,
        use_container_width=True
    )

    st.caption(
        "Red indicates departmental overtime expenditure "
        "above the organisational benchmark. Blue indicates "
        "overtime expenditure at or below the benchmark."
    )

    # ==========================================================
    # 11.9.6.6 Automated Financial Performance Insights
    # ==========================================================

    st.markdown("---")

    st.subheader("Financial Performance Insights")

    st.caption(
        "Automatically generated financial insights "
        "to support strategic management decisions."
    )

    # Calculate annual financial indicators

    annual_gross = department_performance[
        "annual_gross_payroll"
    ].sum()

    annual_net = department_performance[
        "annual_net_payroll"
    ].sum()

    annual_overtime = department_performance[
        "annual_overtime_pay"
    ].sum()

    average_monthly_overtime = annual_overtime / 12

    # Identify highest and lowest payroll departments

    highest_payroll = department_performance.loc[
        department_performance[
            "annual_gross_payroll"
        ].idxmax()
    ]

    lowest_payroll = department_performance.loc[
        department_performance[
            "annual_gross_payroll"
        ].idxmin()
    ]

    # Identify highest and lowest overtime percentages

    highest_overtime = department_overtime.loc[
        department_overtime[
            "overtime_share"
        ].idxmax()
    ]

    lowest_overtime = department_overtime.loc[
        department_overtime[
            "overtime_share"
        ].idxmin()
    ]

    # Identify departments above the benchmark

    above_benchmark = department_overtime[
        department_overtime["overtime_share"]
        > overtime_benchmark
    ]

    above_count = len(above_benchmark)

    department_count = len(department_overtime)

    above_names = ", ".join(
        above_benchmark["department_name"].tolist()
    )

    # Display financial insights

    st.markdown("#### Annual Financial Overview")

    st.info(
        f"Total annual gross payroll expenditure was "
        f"£{annual_gross:,.2f}, while net payroll "
        f"amounted to £{annual_net:,.2f}. "
        f"Annual overtime expenditure was "
        f"£{annual_overtime:,.2f}, representing "
        f"{overtime_benchmark:.2f}% of gross payroll."
    )

    st.markdown("#### Departmental Payroll Performance")

    st.info(
        f"{highest_payroll['department_name']} recorded "
        f"the highest gross payroll expenditure at "
        f"£{highest_payroll['annual_gross_payroll']:,.2f}, "
        f"while {lowest_payroll['department_name']} "
        f"recorded the lowest expenditure at "
        f"£{lowest_payroll['annual_gross_payroll']:,.2f}."
    )

    st.markdown("#### Overtime Expenditure Monitoring")

    st.info(
        f"Average monthly overtime expenditure was "
        f"£{average_monthly_overtime:,.2f}. "
        f"{highest_overtime['department_name']} recorded "
        f"the highest overtime share at "
        f"{highest_overtime['overtime_share']:.2f}%."
    )

    st.markdown("#### Departments Requiring Further Review")

    if above_count > 0:

        st.warning(
            f"{above_count} out of {department_count} "
            f"departments exceeded the organisational "
            f"overtime benchmark of "
            f"{overtime_benchmark:.2f}%. "
            f"Departments identified: {above_names}."
        )

    else:

        st.success(
            "No departments exceeded the "
            "organisational overtime benchmark."
        )

    st.markdown("#### Lowest Overtime Dependency")

    st.info(
        f"{lowest_overtime['department_name']} recorded "
        f"the lowest overtime share at "
        f"{lowest_overtime['overtime_share']:.2f}%. "
        f"Management should investigate whether its "
        f"workforce practices could inform improvements "
        f"in other departments."
    )

    # Management recommendations

    st.markdown("#### Strategic Management Recommendations")

    st.markdown("""
- Review overtime expenditure in departments
  exceeding the organisational benchmark.

- Investigate staffing capacity, workload
  distribution and operational demand.

- Monitor monthly payroll expenditure against
  approved departmental budgets.

- Assess whether recruitment or workforce
  redistribution could reduce overtime dependency.

- Review financial and workforce indicators
  regularly to support evidence-based decisions.
""")

    # ==========================================================
    # 11.9.7 Interactive Absence and Sickness Analysis
    # ==========================================================


if selected_page == 'Absence & Sickness Analysis':
    st.markdown("---")

    st.header("Absence and Sickness Performance")

    st.caption(
        "Monitoring employee absence, sickness trends "
        "and departmental workforce availability "
        "to support effective workforce planning."
    )

   

        # ==========================================================
    # 11.9.7.2 Monthly Absence and Sickness Trends
    # ==========================================================

    import plotly.graph_objects as go

    absence_trend = monthly_absence.sort_values(
        "month_number"
    ).copy()

    fig_absence_trend = go.Figure()

    # Total absence days
    fig_absence_trend.add_trace(
        go.Scatter(
            x=absence_trend["month_name"],
            y=absence_trend["total_absence_days"],
            mode="lines+markers",
            name="Total Absence Days",
            line=dict(color="#3B82F6", width=3),
            marker=dict(size=8),
            hovertemplate="%{y:,.0f} days"
        )
    )

    # Sickness absence days
    fig_absence_trend.add_trace(
        go.Scatter(
            x=absence_trend["month_name"],
            y=absence_trend["total_sickness_days"],
            mode="lines+markers",
            name="Sickness Absence Days",
            line=dict(color="#EF4444", width=3),
            marker=dict(size=8),
            hovertemplate="%{y:,.0f} days"
        )
    )

    # Non-sickness absence days
    fig_absence_trend.add_trace(
        go.Scatter(
            x=absence_trend["month_name"],
            y=absence_trend["non_sickness_absence_days"],
            mode="lines+markers",
            name="Non-Sickness Absence Days",
            line=dict(color="#22C55E", width=3),
            marker=dict(size=8),
            hovertemplate="%{y:,.0f} days"
        )
    )

    fig_absence_trend.update_layout(
        title="Monthly Absence and Sickness Trends - 2025",
        xaxis_title="Month",
        yaxis_title="Number of Absence Days",
        template="plotly_dark",
        hovermode="x unified",
        height=450,
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0
        )
    )

    fig_absence_trend.update_xaxes(
        categoryorder="array",
        categoryarray=absence_trend["month_name"].tolist()
    )

    fig_absence_trend.update_yaxes(
        rangemode="tozero"
    )

    st.plotly_chart(
        fig_absence_trend,
        use_container_width=True
    )

    st.caption(
        "Monthly absence and sickness trends support "
        "the identification of seasonal workforce "
        "availability pressures and operational risks."
    )

    # ==========================================================
    # 11.9.8 Workforce Risk Intelligence
    # ==========================================================


if selected_page == 'Workforce Risk Intelligence':
    st.divider()

    st.header("Workforce Risk Intelligence")

    st.markdown(
        "Identification of departmental workforce risks "
        "to support strategic planning, resource allocation "
        "and management intervention."
    )

    

        # ==========================================================
    # 11.9.8.2 Workforce Risk Analysis and Recommendations
    # ==========================================================

    import plotly.express as px

    risk_data = workforce_risk.copy()

    # Standardise risk category labels
    risk_data["risk_category"] = (
        risk_data["risk_category"]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+risk$", "", regex=True)
        .str.title()
    )

    risk_data = risk_data.sort_values(
        "risk_score",
        ascending=True
    )

    # Risk colour classification
    risk_colours = {
        "High": "#EF4444",
        "Medium": "#EAB308",
        "Low": "#22C55E"
    }

    # Departmental risk visualisation
    fig_risk = px.bar(
        risk_data,
        x="risk_score",
        y="department_name",
        color="risk_category",
        orientation="h",
        text="risk_score",
        color_discrete_map=risk_colours,
        category_orders={
            "department_name":
                risk_data["department_name"].tolist()
        },
        hover_data=[
            "risk_rank",
            "leaver_percentage",
            "sickness_records_per_employee",
            "overtime_percentage",
            "experienced_workforce_percentage"
        ],
        title="Departmental Workforce Risk Ranking - 2025"
    )

    fig_risk.update_traces(
        texttemplate="%{x:.2f}",
        textposition="outside"
    )

    fig_risk.update_layout(
        template="plotly_dark",
        height=500,
        xaxis_title="Workforce Risk Score",
        yaxis_title="Department",
        legend_title="Risk Category",
        margin=dict(l=150, r=70)
    )

    st.plotly_chart(
        fig_risk,
        use_container_width=True
    )

    st.caption(
        "Departmental risk scores support the "
        "prioritisation of workforce interventions "
        "and strategic resource allocation."
    )

    # ==========================================================
    # Departmental Risk Register
    # ==========================================================

    st.subheader("Departmental Risk Register")

    risk_register = risk_data[
        [
            "risk_rank",
            "department_name",
            "risk_score",
            "risk_category",
            "leaver_percentage",
            "sickness_records_per_employee",
            "overtime_percentage",
            "experienced_workforce_percentage"
        ]
    ].sort_values("risk_rank")

    risk_register = risk_register.rename(
        columns={
            "risk_rank": "Risk Rank",
            "department_name": "Department",
            "risk_score": "Risk Score",
            "risk_category": "Risk Category",
            "leaver_percentage": "Leavers (%)",
            "sickness_records_per_employee":
                "Sickness Records per Employee",
            "overtime_percentage": "Overtime (%)",
            "experienced_workforce_percentage":
                "Experienced Workforce (%)"
        }
    )

    def colour_risk_category(value):
        if value == "High":
            return "background-color: #7F1D1D; color: #FCA5A5"
        elif value == "Medium":
            return "background-color: #854D0E; color: #FDE047"
        elif value == "Low":
            return "background-color: #14532D; color: #86EFAC"
        return ""

    styled_risk_register = risk_register.style.map(
        colour_risk_category,
        subset=["Risk Category"]
    ).format({
        "Leavers (%)": "{:.2f}%",
        "Sickness Records per Employee": "{:.2f}",
        "Overtime (%)": "{:.2f}%",
        "Experienced Workforce (%)": "{:.2f}%"
    })

    st.dataframe(
        styled_risk_register,
        width="stretch",
        hide_index=True
    )
    st.download_button(
        label="📥 Download Risk Register (CSV)",
        data=risk_register.to_csv(index=False).encode("utf-8"),
        file_name="workforce_risk_register_2025.csv",
        mime="text/csv"
    )
    # ==================================================
    # Professional Excel Risk Register Export
    # ==================================================

    excel_buffer = BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        risk_register.to_excel(
            writer,
            sheet_name="Risk Register",
            index=False
        )

        worksheet = writer.sheets["Risk Register"]

        # Format column headings
        for cell in worksheet[1]:
            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )
            cell.fill = PatternFill(
                "solid",
                fgColor="17365D"
            )
            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        worksheet.row_dimensions[1].height = 30

        # Risk category colours
        risk_colours = {
            "High": "FFC7CE",
            "Medium": "FFEB9C",
            "Low": "C6EFCE"
        }

        risk_fonts = {
            "High": "9C0006",
            "Medium": "9C6500",
            "Low": "006100"
        }

        for row in range(2, worksheet.max_row + 1):

            risk_cell = worksheet.cell(row=row, column=4)
            category = risk_cell.value

            if category in risk_colours:
                risk_cell.fill = PatternFill(
                    "solid",
                    fgColor=risk_colours[category]
                )

                risk_cell.font = Font(
                    bold=True,
                    color=risk_fonts[category]
                )

            # Percentage formatting
            for column in [5, 7, 8]:
                cell = worksheet.cell(
                    row=row,
                    column=column
                )

                if isinstance(cell.value, (int, float)):
                    cell.value = cell.value / 100
                    cell.number_format = "0.00%"

            # Sickness records formatting
            worksheet.cell(
                row=row,
                column=6
            ).number_format = "0.00"

        # Automatically adjust column widths
        for column in worksheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            worksheet.column_dimensions[
                column_letter
            ].width = max_length + 5

        # Freeze header and enable filters
        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

    excel_buffer.seek(0)

    st.download_button(
        label="📊 Download Risk Register (Excel)",
        data=excel_buffer.getvalue(),
        file_name="workforce_risk_register_2025.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    # ==========================================================
    # Automated Risk Insights
    # ==========================================================

    st.subheader("Automated Workforce Risk Insights")

    high_risk = risk_data[
        risk_data["risk_category"] == "High"
    ]

    medium_risk = risk_data[
        risk_data["risk_category"] == "Medium"
    ]

    low_risk = risk_data[
        risk_data["risk_category"] == "Low"
    ]

    highest_risk_score = risk_data["risk_score"].max()

    highest_risk_departments = risk_data.loc[
        risk_data["risk_score"] == highest_risk_score,
        "department_name"
    ].tolist()

    highest_risk_names = " and ".join(
        highest_risk_departments
    )

    total_departments = len(risk_data)

    high_risk_percentage = (
        len(high_risk) / total_departments * 100
    )

    col1, col2, col3 = st.columns(3)

    for column, label, value, colour in [
        (col1, "High Risk Departments", len(high_risk), "#F87171"),
        (col2, "Medium Risk Departments", len(medium_risk), "#FACC15"),
        (col3, "Low Risk Departments", len(low_risk), "#4ADE80")
    ]:
        column.markdown(
            f"""
            <div style="
                background: rgba(59, 130, 246, 0.12);
                border: 1px solid rgba(148, 163, 184, 0.25);
                border-top: 3px solid {colour};
                border-radius: 12px;
                padding: 20px;
            ">
                <div style="font-size: 14px; font-weight: 600;">
                    {label}
                </div>
                <div style="
                    font-size: 32px;
                    font-weight: 700;
                    color: {colour};
                ">
                    {value}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.warning(
        f"{len(high_risk)} out of "
        f"{total_departments} departments "
        f"({high_risk_percentage:.1f}%) "
        "are classified as high risk."
    )

    st.info(
        f"The highest workforce risk score of "
        f"{highest_risk_score:.2f} was recorded by "
        f"{highest_risk_names}."
    )

    if not high_risk.empty:

        st.markdown("**Priority Departments for Review**")

        for department in high_risk["department_name"]:
            st.write(f"- {department}")

    # ==========================================================
    # Strategic Management Recommendations
    # ==========================================================

    st.subheader("Strategic Management Recommendations")

    st.markdown("""
- Prioritise workforce reviews in high-risk departments.
- Investigate employee departures and retention challenges.
- Review sickness absence patterns and wellbeing support.
- Assess overtime dependency and staffing capacity.
- Develop succession plans to retain organisational knowledge.
- Monitor medium-risk departments to identify emerging risks.
- Review departmental risk indicators regularly.
""")

    st.caption(
        "Risk classifications are decision-support "
        "indicators and should be reviewed alongside "
        "operational evidence and management judgement."
    )