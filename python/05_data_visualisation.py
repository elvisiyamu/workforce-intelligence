# ==========================================
# WORKFORCE INTELLIGENCE PROJECT
# 05 - Data Visualisation
# ==========================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from database_connection import engine

# ==========================================
# 11.7.1 - Visualisation Environment Setup
# ==========================================

# Define project directory

BASE_DIR = Path(__file__).resolve().parent.parent

# Create chart output directory

CHART_DIR = BASE_DIR / "reports" / "charts"

CHART_DIR.mkdir(parents=True, exist_ok=True)

# Configure visualisation style

sns.set_theme(style="whitegrid")

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 300
plt.rcParams["font.size"] = 11

# Extract reporting datasets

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

# Confirm successful setup

print("\nVISUALISATION ENVIRONMENT SETUP")
print("=" * 70)

print(f"Executive KPIs: {len(executive)} rows")
print(f"Department performance: {len(departments)} rows")
print(f"Monthly workforce: {len(workforce)} rows")
print(f"Monthly payroll: {len(payroll)} rows")
print(f"Monthly absence: {len(absence)} rows")
print(f"Workforce risk: {len(risk)} rows")

print(f"\nChart output directory: {CHART_DIR}")

print("\nVisualisation environment setup completed successfully.")

# ==================================================
# 11.7.2 - Workforce Headcount Trend Visualisation
# ==================================================

workforce_chart = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_workforce_trends",
    engine
)

workforce_chart = workforce_chart.sort_values(
    "month_number"
)

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    workforce_chart["month_name"],
    workforce_chart["opening_headcount"],
    marker="o",
    linewidth=2,
    color="#2563EB",
    label="Opening Headcount"
)

ax.plot(
    workforce_chart["month_name"],
    workforce_chart["closing_headcount"],
    marker="o",
    linewidth=2,
    color="#DC2626",
    label="Closing Headcount"
)

ax.set_title(
    "Monthly Workforce Headcount Trend - 2025",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Month")
ax.set_ylabel("Number of Employees")

ax.legend()
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()

plt.savefig(
    BASE_DIR / "reports" / "charts" /
    "01_workforce_headcount_trend.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nWorkforce headcount chart created successfully.")

# ==================================================
# 11.7.3 - Departmental Turnover Rate Visualisation
# ==================================================

department_chart = pd.read_sql(
    "SELECT * FROM reporting.vw_department_performance",
    engine
)

# Sort departments by turnover rate
department_chart = department_chart.sort_values(
    "turnover_rate",
    ascending=True
)

# Calculate average departmental turnover
average_turnover = department_chart[
    "turnover_rate"
].mean()

# Assign colours based on average turnover
colours = [
    "#DC2626" if rate > average_turnover
    else "#2563EB"
    for rate in department_chart["turnover_rate"]
]

# Create horizontal bar chart
fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(
    department_chart["department_name"],
    department_chart["turnover_rate"],
    color=colours
)

# Add average reference line
ax.axvline(
    average_turnover,
    color="black",
    linestyle="--",
    linewidth=1.5,
    label=f"Average: {average_turnover:.2f}%"
)

# Add percentage labels
ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=5
)

# Chart formatting
ax.set_title(
    "Departmental Employee Turnover Rate - 2025",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Employee Turnover Rate (%)")
ax.set_ylabel("Department")

ax.set_xlim(
    0,
    department_chart["turnover_rate"].max() * 1.2
)

ax.legend()
ax.grid(axis="x", alpha=0.3)

plt.tight_layout()

# Save chart
plt.savefig(
    BASE_DIR / "reports" / "charts" /
    "02_departmental_turnover_rate.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(
    "\nDepartmental turnover chart created successfully."
)

# ==================================================
# 11.7.4 - Monthly Payroll and Overtime Visualisation
# ==================================================

from matplotlib.ticker import FuncFormatter

payroll_chart = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_payroll_trends",
    engine
)

# Sort chronologically
payroll_chart = payroll_chart.sort_values(
    "month_number"
)

# Create chart with two vertical axes
fig, ax1 = plt.subplots(figsize=(12, 6))

# Gross payroll line
ax1.plot(
    payroll_chart["month_name"],
    payroll_chart["total_gross_pay"],
    color="#2563EB",
    marker="o",
    linewidth=2.5,
    label="Gross Payroll"
)

ax1.set_xlabel("Month")
ax1.set_ylabel(
    "Gross Payroll (£)",
    color="#2563EB"
)

ax1.tick_params(
    axis="y",
    labelcolor="#2563EB"
)

ax1.yaxis.set_major_formatter(
    FuncFormatter(
        lambda x, pos: f"£{x / 1000000:.2f}m"
    )
)

# Create secondary axis for overtime
ax2 = ax1.twinx()

ax2.plot(
    payroll_chart["month_name"],
    payroll_chart["total_overtime_pay"],
    color="#EA580C",
    marker="s",
    linewidth=2,
    linestyle="--",
    label="Overtime Pay"
)

ax2.set_ylabel(
    "Overtime Pay (£)",
    color="#EA580C"
)

ax2.tick_params(
    axis="y",
    labelcolor="#EA580C"
)

ax2.yaxis.set_major_formatter(
    FuncFormatter(
        lambda x, pos: f"£{x / 1000:.0f}k"
    )
)

# Chart title
ax1.set_title(
    "Monthly Payroll and Overtime Trends - 2025",
    fontsize=16,
    fontweight="bold"
)

# Combine legends
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()

ax1.legend(
    lines1 + lines2,
    labels1 + labels2,
    loc="upper right"
)

ax1.grid(axis="y", alpha=0.3)
ax2.grid(False)

plt.tight_layout()

# Save chart
plt.savefig(
    BASE_DIR / "reports" / "charts" /
    "03_monthly_payroll_overtime.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(
    "\nMonthly payroll and overtime chart "
    "created successfully."
)

# ==================================================
# 11.7.5 - Absence and Sickness Trend Visualisation
# ==================================================

absence_chart = pd.read_sql(
    "SELECT * FROM reporting.vw_monthly_absence_trends",
    engine
)

# Sort months chronologically
absence_chart = absence_chart.sort_values(
    "month_number"
)

# Calculate non-sickness absence days
absence_chart["other_absence_days"] = (
    absence_chart["total_absence_days"]
    - absence_chart["total_sickness_days"]
)

# Create chart
fig, ax = plt.subplots(figsize=(12, 6))

# Non-sickness absence bars
ax.bar(
    absence_chart["month_name"],
    absence_chart["other_absence_days"],
    color="#2563EB",
    label="Other Absence"
)

# Stack sickness absence bars
ax.bar(
    absence_chart["month_name"],
    absence_chart["total_sickness_days"],
    bottom=absence_chart["other_absence_days"],
    color="#DC2626",
    label="Sickness Absence"
)

# Calculate average monthly absence
average_absence = absence_chart[
    "total_absence_days"
].mean()

# Add average reference line
ax.axhline(
    average_absence,
    color="black",
    linestyle="--",
    linewidth=1.5,
    label=f"Average: {average_absence:.1f} days"
)

# Add total absence labels
for month, total in zip(
    absence_chart["month_name"],
    absence_chart["total_absence_days"]
):
    ax.text(
        month,
        total + 10,
        f"{total:,.0f}",
        ha="center",
        fontsize=9
    )

# Chart formatting
ax.set_title(
    "Monthly Absence and Sickness Trends - 2025",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Month")
ax.set_ylabel("Number of Absence Days")

ax.set_ylim(
    0,
    absence_chart["total_absence_days"].max() * 1.2
)

ax.legend(loc="upper right")
ax.grid(axis="y", alpha=0.3)

plt.tight_layout()

# Save chart
plt.savefig(
    BASE_DIR / "reports" / "charts" /
    "04_monthly_absence_sickness.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(
    "\nMonthly absence and sickness chart "
    "created successfully."
)

# ==================================================
# 11.7.6 - Workforce Risk Visualisation
# ==================================================

risk_chart = pd.read_sql(
    "SELECT * FROM reporting.vw_workforce_risk",
    engine
)

# Sort departments by risk score
risk_chart = risk_chart.sort_values(
    "risk_score",
    ascending=True
)

# Define risk colours
risk_colours = {
    "High Risk": "#DC2626",
    "Medium Risk": "#F59E0B",
    "Low Risk": "#16A34A"
}

# Assign colours to departments
colours = risk_chart["risk_category"].map(
    risk_colours
).fillna("#9CA3AF")

# Create horizontal bar chart
fig, ax = plt.subplots(figsize=(12, 6))

bars = ax.barh(
    risk_chart["department_name"],
    risk_chart["risk_score"],
    color=colours
)

# Add risk score and category labels
for bar, score, category in zip(
    bars,
    risk_chart["risk_score"],
    risk_chart["risk_category"]
):
    ax.text(
        bar.get_width() + 0.05,
        bar.get_y() + bar.get_height() / 2,
        f"{score} - {category}",
        va="center",
        fontsize=10
    )

# Create risk legend
from matplotlib.patches import Patch

legend_items = [
    Patch(
        facecolor=colour,
        label=category
    )
    for category, colour in risk_colours.items()
]

ax.legend(
    handles=legend_items,
    loc="lower right"
)

# Chart formatting
ax.set_title(
    "Departmental Workforce Risk Assessment - 2025",
    fontsize=16,
    fontweight="bold"
)

ax.set_xlabel("Workforce Risk Score")
ax.set_ylabel("Department")

ax.set_xlim(
    0,
    risk_chart["risk_score"].max() + 1.5
)

ax.set_xticks(
    range(
        0,
        int(risk_chart["risk_score"].max()) + 1
    )
)

ax.grid(axis="x", alpha=0.3)
ax.set_axisbelow(True)

plt.tight_layout()

# Save chart
plt.savefig(
    BASE_DIR / "reports" / "charts" /
    "05_departmental_workforce_risk.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print(
    "\nDepartmental workforce risk chart "
    "created successfully."
)

print(
    "\nALL DATA VISUALISATIONS COMPLETED"
)