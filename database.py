"""SQLite storage layer for the Expense Tracker CLI."""
import sqlite3
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent / "data" / "expenses.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_type TEXT NOT NULL CHECK(transaction_type IN ('income', 'expense')),
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                description TEXT DEFAULT ''
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date)")


def add_transaction(transaction_type: str, date: str, category: str,
                    amount: float, description: str = "") -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO transactions
               (transaction_type, date, category, amount, description)
               VALUES (?, ?, ?, ?, ?)""",
            (transaction_type, date, category, amount, description),
        )
        return cursor.lastrowid


def get_transactions(month: Optional[str] = None):
    query = "SELECT * FROM transactions"
    params = ()
    if month:
        query += " WHERE substr(date, 1, 7) = ?"
        params = (month,)
    query += " ORDER BY date DESC, id DESC"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def get_monthly_totals(month: str):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT transaction_type, COALESCE(SUM(amount), 0) AS total
            FROM transactions
            WHERE substr(date, 1, 7) = ?
            GROUP BY transaction_type
        """, (month,)).fetchall()
    totals = {"income": 0.0, "expense": 0.0}
    for row in rows:
        totals[row["transaction_type"]] = float(row["total"])
    return totals


def delete_transaction(transaction_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
        return cursor.rowcount > 0
