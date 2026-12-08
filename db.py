import sqlite3


def init_db(db_path: str = "cctv_monitor.db") -> sqlite3.Connection:
  conn = sqlite3.connect(db_path, check_same_thread=False)
  conn.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_name TEXT,
            zone_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            start_ts REAL NOT NULL,
            end_ts REAL NOT NULL,
            details TEXT
        )
        """)
  conn.commit()
  return conn


def log_event(
    conn: sqlite3.Connection,
    staff_name: str | None,
    zone_id: str,
    event_type: str,
    start_ts: float,
    end_ts: float,
    details: str = "",
) -> None:
  conn.execute(
      """
        INSERT INTO events (staff_name, zone_id, event_type, start_ts, end_ts, details)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
      (staff_name, zone_id, event_type, start_ts, end_ts, details),
  )
  conn.commit()