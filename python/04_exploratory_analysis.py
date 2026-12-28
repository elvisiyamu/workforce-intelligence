# ==========================================
# WORKFORCE INTELLIGENCE PROJECT
# 04 - Exploratory Data Analysis
# ==========================================

import pandas as pd
from database_connection import engine

# Load reporting datasets

executive = pd.read_sql(
    "SELECT * FROM reporting.vw_executive_kpis",
    engine
)

departments = pd.read_sql(
    "SELECT * FROM reporting.vw_department_performance",
    engine
)

workforce = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_workforce_trends",
    engine
)

payroll = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_payroll_trends",
    engine
)

absence = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_absence_trends",
    engine
)

risk = pd.read_sql(
    "SELECT * FROM reporting.vw_workforce_risk",
    engine
)

# 11.6.1 - Dataset overview

datasets = {
    "Executive KPIs": executive,
    "Department Performance": departments,
    "Monthly Workforce": workforce,
    "Monthly Payroll": payroll,
    "Monthly Absence": absence,
    "Workforce Risk": risk
}

print("\nEXPLORATORY DATA ANALYSIS")
print("=" * 70)

for name, df in datasets.items():

    print(f"\nDataset: {name}")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

print("\nDataset overview completed successfully.")

# ==========================================
# 11.6.2 - Descriptive Statistical Analysis
# ==========================================

print("\nDESCRIPTIVE STATISTICAL ANALYSIS")
print("=" * 70)

analysis_datasets = {
    "Department Performance": departments,
    "Monthly Workforce": workforce,
    "Monthly Payroll": payroll,
    "Monthly Absence": absence,
    "Workforce Risk": risk
}

for name, df in analysis_datasets.items():

    print(f"\n{name}")
    print("-" * 70)

    numeric_data = df.select_dtypes(
        include="number"
    )

    print(
        numeric_data.describe()
        .transpose()
        .round(2)
        .to_string()
    )

print("\nDescriptive statistical analysis completed successfully.")

# ==========================================
# 11.6.3 - Departmental Workforce Performance
# ==========================================

print("\nDEPARTMENTAL WORKFORCE PERFORMANCE")
print("=" * 70)

# Select relevant workforce metrics
department_analysis = departments[
    [
        "department_name",
        "total_employees",
        "active_employees",
        "total_leavers",
        "turnover_rate",
        "retention_rate"
    ]
].copy()

# Rank departments by turnover
department_analysis = department_analysis.sort_values(
    by="turnover_rate",
    ascending=False
)

print("\nDepartmental Performance Ranking:")
print(department_analysis.to_string(index=False))

# Calculate average departmental turnover
average_turnover = department_analysis[
    "turnover_rate"
].mean()

print(
    f"\nAverage departmental turnover: "
    f"{average_turnover:.2f}%"
)

# Identify departments above average turnover
above_average = department_analysis[
    department_analysis["turnover_rate"]
    > average_turnover
]

print("\nDepartments Above Average Turnover:")
print(above_average.to_string(index=False))

# Identify highest and lowest turnover
highest = department_analysis.iloc[0]
lowest = department_analysis.iloc[-1]

print("\nKEY BUSINESS INSIGHTS")
print("-" * 70)

print(
    f"Highest turnover: "
    f"{highest['department_name']} "
    f"({highest['turnover_rate']:.2f}%)"
)

print(
    f"Lowest turnover: "
    f"{lowest['department_name']} "
    f"({lowest['turnover_rate']:.2f}%)"
)

print(
    f"Departments above average turnover: "
    f"{len(above_average)}"
)

print("\nDepartmental analysis completed successfully.")

# ==========================================
# 11.6.4 - Monthly Workforce Trend Analysis
# ==========================================

print("\nMONTHLY WORKFORCE TREND ANALYSIS")
print("=" * 70)

monthly_analysis = workforce.sort_values(
    by="month_number"
).copy()

# Display monthly workforce performance
print(
    monthly_analysis[
        [
            "month_name",
            "opening_headcount",
            "closing_headcount",
            "total_leavers",
            "monthly_turnover_rate",
            "net_workforce_change"
        ]
    ].to_string(index=False)
)

# Calculate annual workforce changes
opening = monthly_analysis.iloc[0][
    "opening_headcount"
]

closing = monthly_analysis.iloc[-1][
    "closing_headcount"
]

net_change = closing - opening

percentage_change = (
    net_change / opening
) * 100

# Identify month with highest turnover
highest_month = monthly_analysis.loc[
    monthly_analysis[
        "monthly_turnover_rate"
    ].idxmax()
]

# Identify month with lowest turnover
lowest_month = monthly_analysis.loc[
    monthly_analysis[
        "monthly_turnover_rate"
    ].idxmin()
]

print("\nKEY WORKFORCE TREND INSIGHTS")
print("-" * 70)

print(f"Opening headcount: {opening}")
print(f"Closing headcount: {closing}")
print(f"Net workforce change: {net_change}")

print(
    f"Workforce percentage change: "
    f"{percentage_change:.2f}%"
)

print(
    f"Highest turnover month: "
    f"{highest_month['month_name']} "
    f"({highest_month['monthly_turnover_rate']:.2f}%)"
)

print(
    f"Lowest turnover month: "
    f"{lowest_month['month_name']} "
    f"({lowest_month['monthly_turnover_rate']:.2f}%)"
)

print("\nMonthly workforce analysis completed successfully.")

# ==========================================
# 11.6.5 - Payroll Expenditure Analysis
# ==========================================

print("\nPAYROLL EXPENDITURE ANALYSIS")
print("=" * 70)

payroll_analysis = payroll.sort_values(
    by="month_number"
).copy()

print(
    payroll_analysis[
        [
            "month_name",
            "total_gross_pay",
            "total_overtime_pay",
            "total_net_pay",
            "overtime_percentage"
        ]
    ].to_string(index=False)
)

# Annual payroll metrics
annual_gross = payroll_analysis["total_gross_pay"].sum()

annual_overtime = payroll_analysis["total_overtime_pay"].sum()

annual_net = payroll_analysis["total_net_pay"].sum()

average_monthly_payroll = payroll_analysis["total_gross_pay"].mean()

overtime_share = (annual_overtime / annual_gross) * 100

# Highest and lowest payroll months
highest_payroll = payroll_analysis.loc[
    payroll_analysis["total_gross_pay"].idxmax()
]

lowest_payroll = payroll_analysis.loc[
    payroll_analysis["total_gross_pay"].idxmin()
]

highest_overtime = payroll_analysis.loc[
    payroll_analysis["total_overtime_pay"].idxmax()
]

# Monthly payroll change
first_payroll = payroll_analysis.iloc[0]["total_gross_pay"]

last_payroll = payroll_analysis.iloc[-1]["total_gross_pay"]

payroll_change = last_payroll - first_payroll

payroll_change_percentage = (
    payroll_change / first_payroll
) * 100

print("\nKEY PAYROLL INSIGHTS")
print("-" * 70)

print(f"Annual gross payroll: £{annual_gross:,.2f}")
print(f"Annual overtime: £{annual_overtime:,.2f}")
print(f"Annual net payroll: £{annual_net:,.2f}")
print(f"Average monthly payroll: £{average_monthly_payroll:,.2f}")
print(f"Overtime share: {overtime_share:.2f}%")

print(
    f"Highest payroll month: "
    f"{highest_payroll['month_name']} "
    f"(£{highest_payroll['total_gross_pay']:,.2f})"
)

print(
    f"Lowest payroll month: "
    f"{lowest_payroll['month_name']} "
    f"(£{lowest_payroll['total_gross_pay']:,.2f})"
)

print(
    f"Highest overtime month: "
    f"{highest_overtime['month_name']} "
    f"(£{highest_overtime['total_overtime_pay']:,.2f})"
)

print(f"Payroll change: £{payroll_change:,.2f}")
print(f"Payroll percentage change: {payroll_change_percentage:.2f}%")

print("\nPayroll analysis completed successfully.")

# ==========================================
# 11.6.6 - Absence and Sickness Analysis
# ==========================================

print("\nABSENCE AND SICKNESS ANALYSIS")
print("=" * 70)

absence_analysis = absence.sort_values(
    by="month_number"
).copy()

print(
    absence_analysis[
        [
            "month_name",
            "employees_affected",
            "total_absence_records",
            "total_absence_days",
            "sickness_records",
            "total_sickness_days",
            "sickness_share_of_absence"
        ]
    ].to_string(index=False)
)

# Annual absence metrics

annual_absence_records = (
    absence_analysis["total_absence_records"].sum()
)

annual_absence_days = (
    absence_analysis["total_absence_days"].sum()
)

annual_sickness_records = (
    absence_analysis["sickness_records"].sum()
)

annual_sickness_days = (
    absence_analysis["total_sickness_days"].sum()
)

average_monthly_absence = (
    absence_analysis["total_absence_days"].mean()
)

sickness_share = (
    annual_sickness_days / annual_absence_days
) * 100

# Highest and lowest absence months

highest_absence = absence_analysis.loc[
    absence_analysis["total_absence_days"].idxmax()
]

lowest_absence = absence_analysis.loc[
    absence_analysis["total_absence_days"].idxmin()
]

highest_sickness = absence_analysis.loc[
    absence_analysis["total_sickness_days"].idxmax()
]

lowest_sickness = absence_analysis.loc[
    absence_analysis["total_sickness_days"].idxmin()
]

# Key business insights

print("\nKEY ABSENCE AND SICKNESS INSIGHTS")
print("-" * 70)

print(f"Annual absence records: {annual_absence_records:,}")

print(f"Annual absence days: {annual_absence_days:,}")

print(f"Annual sickness records: {annual_sickness_records:,}")

print(f"Annual sickness days: {annual_sickness_days:,}")

print(
    f"Average monthly absence days: "
    f"{average_monthly_absence:.2f}"
)

print(f"Sickness share of absence: {sickness_share:.2f}%")

print(
    f"Highest absence month: "
    f"{highest_absence['month_name']} "
    f"({highest_absence['total_absence_days']} days)"
)

print(
    f"Lowest absence month: "
    f"{lowest_absence['month_name']} "
    f"({lowest_absence['total_absence_days']} days)"
)

print(
    f"Highest sickness month: "
    f"{highest_sickness['month_name']} "
    f"({highest_sickness['total_sickness_days']} days)"
)

print(
    f"Lowest sickness month: "
    f"{lowest_sickness['month_name']} "
    f"({lowest_sickness['total_sickness_days']} days)"
)

print("\nAbsence and sickness analysis completed successfully.")

# ==========================================
# 11.6.7 - Workforce Risk Analysis
# ==========================================

print("\nWORKFORCE RISK ANALYSIS")
print("=" * 70)

risk_analysis = risk.sort_values(
    by=["risk_rank", "department_name"]
).copy()

print(
    risk_analysis[
        [
            "department_name",
            "total_employees",
            "active_employees",
            "leaver_percentage",
            "sickness_records_per_employee",
            "overtime_percentage",
            "experienced_workforce_percentage",
            "risk_score",
            "risk_category",
            "risk_rank"
        ]
    ].to_string(index=False)
)

# Risk category distribution

risk_distribution = (
    risk_analysis["risk_category"]
    .value_counts()
    .reindex(
        ["High Risk", "Medium Risk", "Low Risk"],
        fill_value=0
    )
)

print("\nRISK CATEGORY DISTRIBUTION")
print("-" * 70)

print(risk_distribution.to_string())

# Identify departments by risk category

high_risk = risk_analysis[
    risk_analysis["risk_category"] == "High Risk"
]

medium_risk = risk_analysis[
    risk_analysis["risk_category"] == "Medium Risk"
]

low_risk = risk_analysis[
    risk_analysis["risk_category"] == "Low Risk"
]

# Calculate risk indicators

total_departments = len(risk_analysis)

average_risk_score = (
    risk_analysis["risk_score"].mean()
)

high_risk_percentage = (
    len(high_risk) / total_departments
) * 100

# Key business insights

print("\nKEY WORKFORCE RISK INSIGHTS")
print("-" * 70)

print(f"Total departments: {total_departments}")

print(f"High-risk departments: {len(high_risk)}")

print(f"Medium-risk departments: {len(medium_risk)}")

print(f"Low-risk departments: {len(low_risk)}")

print(f"Average risk score: {average_risk_score:.2f}")

print(
    f"Percentage of high-risk departments: "
    f"{high_risk_percentage:.2f}%"
)

print("\nHIGH-RISK DEPARTMENTS")

print(
    high_risk[
        [
            "department_name",
            "risk_score",
            "risk_category"
        ]
    ].to_string(index=False)
)

print("\nRECOMMENDED MANAGEMENT ACTIONS")

print("High Risk: Prioritise investigation and intervention.")
print("Medium Risk: Monitor indicators and review regularly.")
print("Low Risk: Maintain existing workforce controls.")

print("\nWorkforce risk analysis completed successfully.")

print("\nALL EXPLORATORY DATA ANALYSIS COMPLETED")