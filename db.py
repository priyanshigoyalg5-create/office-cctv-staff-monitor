import json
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
  conn.execute("""
        CREATE TABLE IF NOT EXISTS staff_faces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_name TEXT NOT NULL,
            embedding_json TEXT NOT NULL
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


def save_face_embedding(
    conn: sqlite3.Connection, staff_name: str, embedding: list[float]
) -> None:
  conn.execute(
      "INSERT INTO staff_faces (staff_name, embedding_json) VALUES (?, ?)",
      (staff_name, json.dumps(embedding)),
  )
  conn.commit()


def get_all_face_embeddings(
    conn: sqlite3.Connection,
) -> list[tuple[str, list[float]]]:
  rows = conn.execute(
      "SELECT staff_name, embedding_json FROM staff_faces"
  ).fetchall()
  return [(name, json.loads(emb_str)) for name, emb_str in rows]