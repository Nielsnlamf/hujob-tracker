from pathlib import Path
import sqlite3

DB_PATH = Path.home() / ".local" / "share" / "hujob" / "jobs.db"


def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(
            """
CREATE TABLE IF NOT EXISTS "jobs" (
	"id"	INTEGER,
	"type"	TEXT NOT NULL DEFAULT TA,
	"status"	TEXT NOT NULL DEFAULT 'Work done',
	"paid"	INTEGER NOT NULL DEFAULT 0,
	"created_at"	TEXT NOT NULL default current_date,
	"job_date"	TEXT NOT NULL DEFAULT current_date,
	"hours"	NUMERIC,
	"description"	TEXT,
	"employer"	TEXT NOT NULL DEFAULT 'Institute',
	"salary"	NUMERIC DEFAULT 69,
	PRIMARY KEY("id" AUTOINCREMENT)
);
"""
)
    return conn

def find_jobs_by_payment_status(conn: sqlite3.Connection, target: str = "0") -> list[sqlite3.Row] | None:
    cleaned = target.strip()
    if not cleaned:
        return None
    if cleaned.isdigit():
        return conn.execute(
            "SELECT * FROM jobs WHERE paid = ?",
            (int(cleaned),),
        ).fetchall()
    return conn.execute(
        "SELECT * FROM jobs WHERE LOWER(name) LIKE %?%",
        (cleaned,),
    ).fetchall()

