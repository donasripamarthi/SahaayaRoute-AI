
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sahaayaroute.db"

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS accidents (
                incident_id TEXT PRIMARY KEY,
                reporter_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL,
                reported_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)
        connection.commit()

def save_accident(incident):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO accidents VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            incident["incident_id"],
            incident["reporter_name"],
            incident["phone"],
            incident["latitude"],
            incident["longitude"],
            incident["description"],
            incident["severity"],
            incident["reported_at"],
            incident["status"]
        ))
        connection.commit()

def get_all_accidents():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM accidents ORDER BY reported_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]

def update_accident_status(incident_id, status):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE accidents
            SET status = ?
            WHERE incident_id = ?
            """,
            (status, incident_id)
        )

        connection.commit()
        return cursor.rowcount > 0
