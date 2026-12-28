# ==========================================
# WORKFORCE INTELLIGENCE PROJECT
# 03 - Data Validation
# ==========================================

import pandas as pd
from database_connection import engine

expected_rows = {
    "vw_executive_kpis": 1,
    "vw_department_performance": 8,
    "vw_monthly_workforce_trends": 12,
    "vw_monthly_payroll_trends": 12,
    "vw_monthly_absence_trends": 12,
    "vw_workforce_risk": 8
}

validation_results = []

for view, expected in expected_rows.items():

    df = pd.read_sql(
        f"SELECT * FROM reporting.{view}",
        engine
    )

    actual = len(df)
    duplicates = df.duplicated().sum()
    missing = df.isnull().sum().sum()

    status = (
        "PASS"
        if actual == expected and duplicates == 0
        else "FAIL"
    )

    validation_results.append({
        "dataset": view,
        "expected_rows": expected,
        "actual_rows": actual,
        "duplicates": duplicates,
        "missing_values": missing,
        "status": status
    })

results = pd.DataFrame(validation_results)

print("\nDATA VALIDATION REPORT")
print("=" * 80)
print(results.to_string(index=False))

if results["status"].eq("PASS").all():
    print("\nAll row count and duplicate checks passed!")
else:
    print("\nSome validation checks failed.")

    # ==========================================
# 11.5 - Missing Value Investigation
# ==========================================

print("\nMISSING VALUE INVESTIGATION")
print("=" * 80)

for view in expected_rows:

    df = pd.read_sql(
        f"SELECT * FROM reporting.{view}",
        engine
    )

    missing_columns = df.isnull().sum()
    missing_columns = missing_columns[
        missing_columns > 0
    ]

    if not missing_columns.empty:

        print(f"\nDataset: {view}")

        print("\nColumns with missing values:")
        print(missing_columns)

        print("\nAffected records:")

        print(
            df[df.isnull().any(axis=1)]
            .to_string(index=False)
        )

print("\nMissing value investigation completed.")