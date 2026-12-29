from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .status import MonitorEvent, UPSState, _to_float


class Repository:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                PRAGMA journal_mode = WAL;

                CREATE TABLE IF NOT EXISTS samples (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    monitor_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    connected INTEGER NOT NULL,
                    error TEXT,
                    status_raw TEXT NOT NULL DEFAULT '',
                    status_json TEXT NOT NULL,
                    vars_json TEXT NOT NULL,
                    battery_charge REAL,
                    battery_voltage REAL,
                    input_voltage REAL,
                    output_voltage REAL,
                    output_frequency REAL,
                    load_percent REAL
                );

                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    body TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS samples_created_at ON samples(created_at);
                """
            )

    def save_sample(self, state: UPSState) -> dict[str, Any]:
        values = state.vars
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO samples (
                    monitor_id, created_at, connected, error, status_raw, status_json,
                    vars_json, battery_charge, battery_voltage, input_voltage,
                    output_voltage, output_frequency, load_percent
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    1,
                    state.created_at.isoformat(),
                    1 if state.connected else 0,
                    state.error,
                    state.status.raw,
                    json.dumps(state.status.as_dict(), ensure_ascii=False),
                    json.dumps(values, ensure_ascii=False),
                    state.battery_charge,
                    _to_float(values.get("battery.voltage")),
                    _to_float(values.get("input.voltage")),
                    _to_float(values.get("output.voltage")),
                    _to_float(values.get("output.frequency")),
                    _to_float(values.get("ups.load")),
                ),
            )
            sample_id = cursor.lastrowid
            row = conn.execute("SELECT * FROM samples WHERE id = ?", (sample_id,)).fetchone()
        return _sample_row_to_dict(row)

    def get_latest_sample(self) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM samples ORDER BY id DESC LIMIT 1",
            ).fetchone()
        return _sample_row_to_dict(row) if row else None

    def list_samples(self, limit: int = 120) -> list[dict[str, Any]]:
        limit = min(max(int(limit), 1), 1000)
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM (
                    SELECT * FROM samples ORDER BY created_at DESC, id DESC LIMIT ?
                ) recent_samples
                ORDER BY created_at ASC, id ASC
                """,
                (limit,),
            ).fetchall()
        return [_sample_row_to_dict(row) for row in rows]

    def get_latest_state(self) -> UPSState | None:
        sample = self.get_latest_sample()
        if not sample:
            return None
        state = (UPSState.connected_state(sample["vars"]) if sample["connected"] else
                 UPSState.disconnected_state(sample.get("error") or "disconnected"))
        return replace(state, created_at=datetime.fromisoformat(sample["created_at"]))

    def add_event(self, event: MonitorEvent) -> dict[str, Any]:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO events(created_at, type, title, body, severity, data_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    event.created_at.isoformat(),
                    event.type,
                    event.title,
                    event.body,
                    event.severity,
                    json.dumps(event.data, ensure_ascii=False),
                ),
            )
            event_id = cursor.lastrowid
        return {"id": event_id, **event.as_dict()}

    def list_events(self, limit: int = 50) -> list[dict[str, Any]]:
        limit = min(max(int(limit), 1), 5000)
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [_event_row_to_dict(row) for row in rows]

    def prune_samples(self, days: int) -> int:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM samples WHERE created_at < ?", (cutoff,))
            return cursor.rowcount

    def count_events(self) -> int:
        with self._connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]


def _sample_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    data = _row_to_dict(row)
    data["connected"] = bool(data["connected"])
    data["status"] = json.loads(data.pop("status_json"))
    data["vars"] = json.loads(data.pop("vars_json"))
    return data


def _event_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    data = _row_to_dict(row)
    data["data"] = json.loads(data.pop("data_json"))
    return data


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    if "enabled" in data:
        data["enabled"] = bool(data["enabled"])
    return data

