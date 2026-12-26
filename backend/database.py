
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sahaayaroute.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    with get_connection() as connection:

        # Existing accidents table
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

        # New permanent severity assessments table
        connection.execute("""
            CREATE TABLE IF NOT EXISTS severity_assessments (
                assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                incident_id TEXT NOT NULL,
                assessment TEXT NOT NULL,
                urgent_indicators TEXT,
                observations TEXT,
                recommendation TEXT NOT NULL,
                requires_operator_review INTEGER NOT NULL DEFAULT 1,
                assessed_at TEXT NOT NULL,

                FOREIGN KEY (incident_id)
                REFERENCES accidents(incident_id)
                ON DELETE CASCADE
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


# --------------------------------------------------
# SEVERITY ASSESSMENT DATABASE FUNCTIONS
# --------------------------------------------------

def save_severity_assessment(incident_id, result):

    assessed_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        # Confirm that the accident exists
        accident = connection.execute(
            "SELECT incident_id FROM accidents WHERE incident_id = ?",
            (incident_id,)
        ).fetchone()

        if accident is None:
            raise ValueError("Accident ID does not exist.")

        connection.execute("""
            INSERT INTO severity_assessments (
                incident_id,
                assessment,
                urgent_indicators,
                observations,
                recommendation,
                requires_operator_review,
                assessed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            incident_id,
            result["assessment"],
            json.dumps(result.get("urgent_indicators", [])),
            json.dumps(result.get("observations", [])),
            result["recommendation"],
            int(result.get("requires_operator_review", True)),
            assessed_at
        ))

        connection.commit()

    return {
        "incident_id": incident_id,
        "assessment": result["assessment"],
        "assessed_at": assessed_at
    }


def get_severity_assessments(incident_id):

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT *
            FROM severity_assessments
            WHERE incident_id = ?
            ORDER BY assessed_at DESC
        """, (incident_id,)).fetchall()

        assessments = []

        for row in rows:
            item = dict(row)

            item["urgent_indicators"] = json.loads(
                item["urgent_indicators"] or "[]"
            )

            item["observations"] = json.loads(
                item["observations"] or "[]"
            )

            item["requires_operator_review"] = bool(
                item["requires_operator_review"]
            )

            assessments.append(item)

        return assessments


def get_latest_severity_assessment(incident_id):

    assessments = get_severity_assessments(incident_id)

    if not assessments:
        return None

    return assessments[0]
