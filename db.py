import os
from pathlib import Path

import pyodbc
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

QUERIES_DIR = Path(__file__).parent / "queries"


def load_sql(name: str) -> str:
    """Читает SQL из queries/<name>.py.sql"""
    path = QUERIES_DIR / f"{name}.py.sql"
    # path = / f"{name}.py.sql"
    return path.read_text(encoding="utf-8")


def get_data(sql_query: str, params: tuple = ()) -> pd.DataFrame:
    """Выполняет SELECT-запрос и возвращает DataFrame."""
    conn_str = os.getenv("SQL_CONNECTION_STRING")
    if not conn_str:
        raise RuntimeError("SQL_CONNECTION_STRING не задан в .env")

    with pyodbc.connect(conn_str, timeout=10) as conn:
        df = pd.read_sql(sql_query, conn, params=params)
    return df


def get_full_data(params: tuple = ()) -> pd.DataFrame:
    """Читает SQL из queries/get_full_data.py.sql и возвращает DataFrame."""
    return get_data(load_sql("get_full_data"), params=params)