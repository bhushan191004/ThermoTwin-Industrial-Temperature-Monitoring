"""Thread-safe buffer shared between the acquisition thread and dashboard."""

from __future__ import annotations

import threading
from collections import deque

import pandas as pd

from config import CHANNEL_NAMES


class SharedState:
    def __init__(self, max_history: int = 5000):
        self._lock = threading.Lock()
        self._history: deque = deque(maxlen=max_history)
        self._latest: dict | None = None

        self._flags = {
            "acquiring": False,
            "logging": False,
            "rows_logged": 0,
            "current_file": "",
            "last_error": "",
            "mode": "SIMULATION",
        }

    # Writers: acquisition thread and dashboard controls

    def push(self, record: dict) -> None:
        """Add a new temperature reading."""

        row = {
            "Timestamp": record["timestamp"],
            "Source": record["source"],
        }

        for ch in CHANNEL_NAMES:
            value = record["values"].get(ch)
            row[ch] = float("nan") if value is None else float(value)

        with self._lock:
            self._latest = record
            self._history.append(row)

    def set(self, **kwargs) -> None:
        with self._lock:
            self._flags.update(kwargs)

    def add_rows(self, n: int, current_file: str) -> None:
        with self._lock:
            self._flags["rows_logged"] += n
            self._flags["current_file"] = current_file

    def clear_history(self, include_latest: bool = False) -> None:
        with self._lock:
            self._history.clear()

            if include_latest:
                self._latest = None

    # Readers: dashboard

    def flags(self) -> dict:
        with self._lock:
            return dict(self._flags)

    def snapshot(self) -> dict:
        with self._lock:
            snap = dict(self._flags)
            snap["latest"] = self._latest
            return snap

    def history_frame(self) -> pd.DataFrame:
        with self._lock:
            rows = list(self._history)

        if not rows:
            return pd.DataFrame(
                columns=["Timestamp", "Source", *CHANNEL_NAMES]
            )

        return pd.DataFrame(rows)