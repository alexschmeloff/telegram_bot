# run_sql.py

from engine import engine
from sqlalchemy import text


def run_sql(sql: str):
    with engine.connect() as conn:
        result = conn.execute(text(sql))
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]
