import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv
 
load_dotenv()
 
# ── Connection Pool ────────────────────────────────────────────────────────────
_pool = pooling.MySQLConnectionPool(
    pool_name="banking_pool",
    pool_size=10,
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", 3306)),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "banking_db"),
    autocommit=False,
)
 
 
def get_connection():
    """Borrow a connection from the pool."""
    return _pool.get_connection()
 
 
# ── Generic helpers ────────────────────────────────────────────────────────────
def fetch_one(query: str, params: tuple = ()):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()
 
 
def fetch_all(query: str, params: tuple = ()):
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
 
 
def execute(query: str, params: tuple = ()):
    """Run a single DML statement (INSERT / UPDATE / DELETE)."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
 
 
def execute_transaction(statements: list[tuple]):
    """
    Run multiple (query, params) pairs atomically.
    statements = [(sql1, params1), (sql2, params2), ...]
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        for query, params in statements:
            cursor.execute(query, params)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()