"""Database connection. MySQL by default; DB_URL overrides the connection."""
import os
from sqlalchemy import create_engine

DB_URL = os.getenv(
    "DB_URL",
    "mysql+pymysql://root:root@localhost:3306/credit_risk",
)


def get_engine():
    return create_engine(DB_URL, pool_pre_ping=True)
