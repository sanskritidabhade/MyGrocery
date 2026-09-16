import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()

conn_str = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={os.getenv('AZURE_SQL_SERVER')};"
    f"DATABASE={os.getenv('AZURE_SQL_DATABASE')};"
    f"UID={os.getenv('AZURE_SQL_USER')};"
    f"PWD={os.getenv('AZURE_SQL_PASSWORD')};"
    "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=60;"
)

with pyodbc.connect(conn_str) as conn:
    row = conn.cursor().execute("SELECT DB_NAME(), SYSUTCDATETIME();").fetchone()
    print("Connected to:", row[0], "| server time:", row[1])
