import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

class AuditStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    risk_level TEXT NOT NULL,
                    findings TEXT NOT NULL,
                    action TEXT NOT NULL
                )
            """)

    def _connect(self):
        return sqlite3.connect(self.path)

    def add_event(self, filename, score, level, findings, action):
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO events(created_at,filename,risk_score,risk_level,findings,action) VALUES(?,?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(), filename, score, level,
                 json.dumps(findings), action)
            )

    def list_events(self):
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT created_at,filename,risk_score,risk_level,findings,action FROM events ORDER BY id DESC LIMIT 100"
            ).fetchall()
        return [{
            "Time (UTC)": r[0], "File": r[1], "Score": r[2], "Risk": r[3],
            "Findings": "; ".join(json.loads(r[4])), "Action": r[5]
        } for r in rows]
