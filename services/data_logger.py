"""CSV writing, safe reading, listing and deleting."""
from __future__ import annotations

import csv
import os
import threading
from datetime import datetime
from pathlib import Path

import pandas as pd

from config import CHANNEL_NAMES, CSV_COLUMNS, DATE_FORMAT, TIME_FORMAT

# Prevent readers and writers from accessing a file simultaneously.
FILE_LOCK = threading.Lock()


class DataLogger:
    def __init__(self, data_dir: str, pattern: str):
        self.configure(data_dir, pattern)

    def configure(self, data_dir: str, pattern: str) -> None:
        self._dir = Path(data_dir).expanduser()
        self._pattern = pattern

    def file_for(self, ts: datetime) -> Path:
        return self._dir / (ts.strftime(self._pattern) + ".csv")

    def write(self, ts: datetime, values: dict) -> Path:
        """Append one row, creating the file and header if needed."""
        path = self.file_for(ts)
        path.parent.mkdir(parents=True, exist_ok=True)

        row = [ts.strftime(DATE_FORMAT), ts.strftime(TIME_FORMAT)]

        for ch in CHANNEL_NAMES:
            v = values.get(ch)
            row.append("" if v is None else f"{v:.2f}")

        with FILE_LOCK:
            is_new = (not path.exists()) or path.stat().st_size == 0

            with open(path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)

                if is_new:
                    writer.writerow(CSV_COLUMNS)

                writer.writerow(row)
                f.flush()
                os.fsync(f.fileno())

        return path


def list_csv_files(data_dir: str) -> list[dict]:
    folder = Path(data_dir).expanduser()

    if not folder.is_dir():
        return []

    rows = []

    for p in folder.glob("*.csv"):
        try:
            st = p.stat()
        except OSError:
            continue

        rows.append({
            "name": p.name,
            "path": p,
            "modified": datetime.fromtimestamp(st.st_mtime),
            "size_kb": st.st_size / 1024
        })

    rows.sort(key=lambda r: r["modified"], reverse=True)
    return rows


def read_csv_safe(path) -> pd.DataFrame:
    """Read a logger CSV and create a real Timestamp column."""
    with FILE_LOCK:
        df = pd.read_csv(
            path,
            dtype=str,
            on_bad_lines="skip",
            encoding="utf-8"
        )

    df.columns = [str(c).strip() for c in df.columns]

    if "Date" not in df.columns or "Time" not in df.columns:
        raise ValueError(
            "This file is missing the 'Date' and/or 'Time' columns."
        )

    channels = [c for c in CHANNEL_NAMES if c in df.columns]

    if not channels:
        raise ValueError("This file has no CH1..CHn columns.")

    df["Timestamp"] = pd.to_datetime(
        df["Date"].str.strip() + " " + df["Time"].str.strip(),
        format=f"{DATE_FORMAT} {TIME_FORMAT}",
        errors="coerce"
    )

    for ch in channels:
        df[ch] = pd.to_numeric(df[ch], errors="coerce")

    df = (
        df.dropna(subset=["Timestamp"])
        .sort_values("Timestamp")
        .reset_index(drop=True)
    )

    return df


def channels_in(df: pd.DataFrame) -> list[str]:
    return [c for c in CHANNEL_NAMES if c in df.columns]


def read_bytes_safe(path) -> bytes:
    with FILE_LOCK:
        return Path(path).read_bytes()


def delete_file_safe(path) -> None:
    with FILE_LOCK:
        Path(path).unlink()