# ==================================================
# Workforce Intelligence API
# ==================================================

from fastapi import FastAPI

app = FastAPI(
    title="Workforce Intelligence API",
    description=(
        "Backend API for workforce performance, "
        "financial analysis and departmental risk intelligence."
    ),
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Workforce Intelligence API",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Workforce Intelligence API"
    }

from pathlib import Path
import pandas as pd
import json
from fastapi import HTTPException

DATA_DIR = Path("data/exports/csv").resolve()


def load_dataset(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Dataset {filename} not found"
        )

    df = pd.read_csv(file_path)

    return json.loads(
        df.to_json(orient="records")
    )


@app.get("/api/kpis", tags=["Executive Overview"])
def get_kpis():
    return load_dataset("executive_kpis.csv")


@app.get("/api/workforce", tags=["Workforce"])
def get_workforce():
    return load_dataset("monthly_workforce.csv")


@app.get("/api/payroll", tags=["Finance"])
def get_payroll():
    return load_dataset("monthly_payroll.csv")


@app.get("/api/absence", tags=["Absence"])
def get_absence():
    return load_dataset("monthly_absence.csv")


@app.get("/api/risk", tags=["Risk Intelligence"])
def get_risk():
    return load_dataset("workforce_risk.csv")


@app.get("/api/departments", tags=["Departments"])
def get_departments():
    return load_dataset("department_performance.csv")