import os
import mysql.connector

_DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "campus_match"),
    "charset": "utf8mb4",
    "autocommit": False,
}


def run_query(sql: str, params=None, *, fetch="all", commit=False):
    conn = mysql.connector.connect(**_DB_CONFIG)
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params or ())
        if commit:
            conn.commit()
            return cur.lastrowid
        if fetch == "one":
            return cur.fetchone()
        return cur.fetchall()
    finally:
        conn.close()
