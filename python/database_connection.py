# ==========================================
# WORKFORCE INTELLIGENCE PROJECT
# 01 - PostgreSQL Database Connection
# ==========================================

import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, URL

# Load environment variables
load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# Database connection configuration
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# Create database engine
engine = create_engine(database_url)

# Test database connection
if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database();")
            )

            print("Database connection successful!")
            print("Connected to:", result.scalar())

    except Exception as error:
        print("Database connection failed.")
        print(error)