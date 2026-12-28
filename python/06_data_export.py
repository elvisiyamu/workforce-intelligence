# ==================================================
# WORKFORCE INTELLIGENCE PROJECT
# 06 - Automated Data Export and Reporting
# ==================================================

import pandas as pd

from pathlib import Path
from datetime import datetime
from database_connection import engine

# ==================================================
# 11.8.2 - Export Environment Setup
# ==================================================

# Define project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define export directories
EXPORT_DIR = BASE_DIR / "data" / "exports"
CSV_DIR = EXPORT_DIR / "csv"
EXCEL_DIR = EXPORT_DIR / "excel"

# Create directories automatically
CSV_DIR.mkdir(parents=True, exist_ok=True)
EXCEL_DIR.mkdir(parents=True, exist_ok=True)

# Define reporting views
reporting_views = {
    "executive_kpis": "vw_executive_kpis",
    "department_performance": "vw_department_performance",
    "monthly_workforce": "vw_monthly_workforce_trends",
    "monthly_payroll": "vw_monthly_payroll_trends",
    "monthly_absence": "vw_monthly_absence_trends",
    "workforce_risk": "vw_workforce_risk"
}

# Record export timestamp
export_timestamp = datetime.now()

# Display environment information
print("\nEXPORT ENVIRONMENT SETUP")
print("=" * 70)

print(f"Project directory: {BASE_DIR}")
print(f"CSV directory: {CSV_DIR}")
print(f"Excel directory: {EXCEL_DIR}")
print(f"Reporting datasets: {len(reporting_views)}")

print(
    f"Export timestamp: "
    f"{export_timestamp:%Y-%m-%d %H:%M:%S}"
)

print("\nExport environment setup completed successfully.")

# ==================================================
# 11.8.3 - Automated CSV Data Export
# ==================================================

print("\nAUTOMATED CSV DATA EXPORT")
print("=" * 70)

# Store extracted datasets for later use
exported_datasets = {}

# Extract and export each reporting view
for dataset_name, view_name in reporting_views.items():

    # Extract data from PostgreSQL
    query = f"SELECT * FROM reporting.{view_name}"

    df = pd.read_sql(query, engine)

    # Store dataset for Excel export
    exported_datasets[dataset_name] = df

    # Define CSV file path
    csv_path = CSV_DIR / f"{dataset_name}.csv"

    # Export dataset to CSV
    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    # Display export information
    print(
        f"{dataset_name}: "
        f"{len(df)} rows, "
        f"{len(df.columns)} columns"
    )

    print(f"Saved to: {csv_path.name}")

print("=" * 70)

print(
    f"Total CSV files exported: "
    f"{len(exported_datasets)}"
)

print("\nAll CSV datasets exported successfully.")

# ==================================================
# 11.8.4 - Automated Excel Workbook Export
# ==================================================

from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

print("\nAUTOMATED EXCEL WORKBOOK EXPORT")
print("=" * 70)

# Define Excel workbook path
excel_path = EXCEL_DIR / "workforce_intelligence_report.xlsx"

# Define professional worksheet names
sheet_names = {
    "executive_kpis": "Executive KPIs",
    "department_performance": "Department Performance",
    "monthly_workforce": "Monthly Workforce",
    "monthly_payroll": "Monthly Payroll",
    "monthly_absence": "Monthly Absence",
    "workforce_risk": "Workforce Risk"
}

# Create Excel workbook
with pd.ExcelWriter(
    excel_path,
    engine="openpyxl"
) as writer:

    for dataset_name, df in exported_datasets.items():

        sheet_name = sheet_names[dataset_name]

        # Export dataset to worksheet
        df.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

        worksheet = writer.sheets[sheet_name]

        # Format column headers
        for cell in worksheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="17365D"
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Freeze header row
        worksheet.freeze_panes = "A2"

        # Enable filters
        worksheet.auto_filter.ref = worksheet.dimensions

        # Automatically adjust column widths
        for column in worksheet.columns:

            max_length = max(
                len(str(cell.value))
                if cell.value is not None else 0
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            worksheet.column_dimensions[
                column_letter
            ].width = min(max_length + 4, 45)

        worksheet.row_dimensions[1].height = 25

        print(
            f"Worksheet created: {sheet_name} "
            f"({len(df)} rows)"
        )

print("=" * 70)

print(f"Excel workbook saved to: {excel_path}")

print(f"Total worksheets: {len(exported_datasets)}")

print("\nExcel workbook exported successfully.")

# ==================================================
# 11.8.5 - Export Validation and Audit Report
# ==================================================

from datetime import date, datetime

print("\nEXPORT VALIDATION AND AUDIT REPORT")
print("=" * 70)


# Identify date columns from the source dataset
def identify_date_columns(df):

    date_columns = []

    for column in df.columns:

        values = df[column].dropna()

        if pd.api.types.is_datetime64_any_dtype(
            df[column]
        ):
            date_columns.append(column)

        elif not values.empty and values.map(
            lambda value: isinstance(
                value, (date, datetime)
            )
        ).all():
            date_columns.append(column)

    return date_columns


# Normalise datasets before comparison
def normalise_dataframe(df, date_columns):

    df = df.copy().reset_index(drop=True)

    for column in date_columns:

        df[column] = pd.to_datetime(
            df[column],
            errors="raise"
        ).astype("datetime64[ns]")

    return df


audit_results = []

for dataset_name, original_df in exported_datasets.items():

    csv_path = CSV_DIR / f"{dataset_name}.csv"

    sheet_name = sheet_names[dataset_name]

    csv_exists = csv_path.exists()

    csv_valid = False
    excel_valid = False

    csv_error = ""
    excel_error = ""

    # Identify source date columns
    date_columns = identify_date_columns(original_df)

    source_df = normalise_dataframe(
        original_df,
        date_columns
    )

    # Validate CSV dataset
    try:

        csv_df = pd.read_csv(csv_path)

        csv_df = normalise_dataframe(
            csv_df,
            date_columns
        )

        pd.testing.assert_frame_equal(
            source_df,
            csv_df,
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-9
        )

        csv_valid = True

    except Exception as error:

        csv_error = str(error)

    # Validate Excel worksheet
    try:

        excel_df = pd.read_excel(
            excel_path,
            sheet_name=sheet_name
        )

        excel_df = normalise_dataframe(
            excel_df,
            date_columns
        )

        pd.testing.assert_frame_equal(
            source_df,
            excel_df,
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-9
        )

        excel_valid = True

    except Exception as error:

        excel_error = str(error)

    # Determine validation status
    status = (
        "PASS"
        if csv_valid and excel_valid
        else "FAIL"
    )

    audit_results.append({
        "dataset": dataset_name,
        "expected_rows": len(original_df),
        "expected_columns": len(original_df.columns),
        "csv_exists": csv_exists,
        "csv_validation": csv_valid,
        "excel_validation": excel_valid,
        "normalised_date_columns": ", ".join(date_columns),
        "validation_status": status,
        "csv_error": csv_error,
        "excel_error": excel_error,
        "export_timestamp": export_timestamp
    })

    print(f"\nDataset: {dataset_name}")
    print(f"Date columns: {date_columns}")
    print(f"CSV validation: {csv_valid}")
    print(f"Excel validation: {excel_valid}")
    print(f"Overall status: {status}")

    if csv_error:
        print(f"CSV error: {csv_error}")

    if excel_error:
        print(f"Excel error: {excel_error}")


# Create audit report
audit_df = pd.DataFrame(audit_results)

audit_path = (
    BASE_DIR
    / "data"
    / "exports"
    / "export_audit_report.csv"
)

audit_df.to_csv(audit_path, index=False)


# Calculate validation summary
total_datasets = len(audit_df)

passed = (
    audit_df["validation_status"] == "PASS"
).sum()

failed = (
    audit_df["validation_status"] == "FAIL"
).sum()

success_rate = (
    passed / total_datasets * 100
    if total_datasets else 0
)

print("\nVALIDATION SUMMARY")
print("=" * 70)

print(f"Total datasets validated: {total_datasets}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Validation success rate: {success_rate:.2f}%")

print(f"\nAudit report saved to: {audit_path}")

if failed == 0:

    print("\nALL EXPORT VALIDATIONS PASSED")
    print("AUTOMATED DATA EXPORT COMPLETED")

else:

    print("\nWARNING: Export validation failures detected.")