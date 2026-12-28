# ==========================================
# WORKFORCE INTELLIGENCE PROJECT
# 02 - Data Extraction from PostgreSQL
# ==========================================

import pandas as pd
from database_connection import engine

# Define reporting views
reporting_views = {
    "executive_kpis": "vw_executive_kpis",
    "department_performance": "vw_department_performance",
    "monthly_workforce": "vw_monthly_workforce_trends",
    "monthly_payroll": "vw_monthly_payroll_trends",
    "monthly_absence": "vw_monthly_absence_trends",
    "workforce_risk": "vw_workforce_risk"
}


# Extract data from PostgreSQL
def extract_reporting_data():

    datasets = {}

    with engine.connect() as connection:

        for name, view in reporting_views.items():

            query = f"SELECT * FROM reporting.{view}"

            df = pd.read_sql(query, connection)

            datasets[name] = df

            print(
                f"{name}: "
                f"{df.shape[0]} rows, "
                f"{df.shape[1]} columns"
            )

    return datasets


# Test data extraction
if __name__ == "__main__":

    print("\nWORKFORCE DATA EXTRACTION")
    print("=" * 50)

    datasets = extract_reporting_data()

    print("=" * 50)
    print("All reporting datasets extracted successfully!")

    print("\nEXECUTIVE KPIs")
    print(datasets["executive_kpis"].T)