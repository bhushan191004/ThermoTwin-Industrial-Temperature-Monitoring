"""Central configuration and settings handling for the Temperature Logger."""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
REPORTS_DIR = BASE_DIR / "Reports"
SETTINGS_FILE = BASE_DIR / "settings.json"

APP_TITLE = "4-Channel Digital Temperature Logger"

NUM_CHANNELS = 4
CHANNEL_NAMES = [f"CH{i}" for i in range(1, NUM_CHANNELS + 1)]

_PALETTE = [
    "#3B82F6", "#22C55E", "#F97316", "#A855F7",
    "#14B8A6", "#EAB308", "#EC4899", "#94A3B8"
]

CHANNEL_COLORS = {
    name: _PALETTE[i]
    for i, name in enumerate(CHANNEL_NAMES)
}

DATE_FORMAT = "%d-%m-%Y"
TIME_FORMAT = "%H:%M:%S"
CSV_COLUMNS = ["Date", "Time", *CHANNEL_NAMES]

THERMOCOUPLE_TYPES = ["B", "E", "J", "K", "N", "R", "S", "T"]
MODES = ["SIMULATION", "THERMOTWIN", "HARDWARE"]
WINDOW_OPTIONS = [1, 5, 15, 30, 60]

# Hardware integration will be added in Stage 3.
HARDWARE_READY = False


def default_settings() -> dict:
    return {
        "mode": "SIMULATION",
        "sampling_interval_s": 1.0,
        "logging_interval_s": 3.0,
        "data_dir": str(DATA_DIR),
        "file_pattern": "%d-%m-%Y",
        "thermocouple_type": "K",
        "channels_enabled": {c: True for c in CHANNEL_NAMES},
        "alarm_low": {c: 0.0 for c in CHANNEL_NAMES},
        "alarm_high": {c: 300.0 for c in CHANNEL_NAMES},
        "graph_window_minutes": 5,
        "graph_max_points": 600,
        "graph_markers": False,
        "simulate_fault_channel": "None",
    }


def load_settings() -> dict:
    """Load saved settings over the defaults."""

    settings = default_settings()

    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            saved = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return settings

    for key, val in saved.items():
        if key not in settings:
            continue

        if isinstance(settings[key], dict) and isinstance(val, dict):
            settings[key].update({
                k: v for k, v in val.items()
                if k in settings[key]
            })
        else:
            settings[key] = val

    if settings["mode"] == "HARDWARE" and not HARDWARE_READY:
        settings["mode"] = "SIMULATION"

    return settings


def save_settings(settings: dict) -> None:
    """Save settings safely using an atomic file replacement."""

    tmp = SETTINGS_FILE.with_suffix(".tmp")

    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)
        f.flush()
        os.fsync(f.fileno())

    os.replace(tmp, SETTINGS_FILE)


def validate_settings(s: dict) -> list[str]:
    """Return validation errors. Empty list means valid settings."""

    errors: list[str] = []

    if s["mode"] not in MODES:
        errors.append("Unknown operating mode.")

    if s["mode"] == "HARDWARE" and not HARDWARE_READY:
        errors.append(
            "Hardware mode is not available yet. Use SIMULATION."
        )

    if not 0.5 <= s["sampling_interval_s"] <= 60:
        errors.append(
            "Sampling interval must be between 0.5 and 60 seconds."
        )

    if not 1 <= s["logging_interval_s"] <= 3600:
        errors.append(
            "Logging interval must be between 1 and 3600 seconds."
        )
    elif s["logging_interval_s"] < s["sampling_interval_s"]:
        errors.append(
            "Logging interval cannot be shorter than sampling interval."
        )

    if s["thermocouple_type"] not in THERMOCOUPLE_TYPES:
        errors.append("Unknown thermocouple type.")

    if not any(s["channels_enabled"].values()):
        errors.append("Enable at least one channel.")

    for ch in CHANNEL_NAMES:
        if s["alarm_low"][ch] >= s["alarm_high"][ch]:
            errors.append(
                f"{ch}: low alarm limit must be below high alarm limit."
            )

    if s["graph_window_minutes"] not in WINDOW_OPTIONS:
        errors.append("Invalid graph window.")

    if not 50 <= s["graph_max_points"] <= 5000:
        errors.append(
            "Graph max points must be between 50 and 5000."
        )

    pattern = s["file_pattern"].strip()

    if not pattern:
        errors.append("File name pattern cannot be empty.")
    else:
        try:
            sample = datetime(2026, 12, 18, 10, 0, 0).strftime(pattern)
        except ValueError:
            errors.append("File name pattern is not valid.")
        else:
            if not sample.strip() or any(
                c in sample for c in '<>:"/\\|?*'
            ):
                errors.append(
                    "File name pattern produces illegal characters."
                )

    if not str(s["data_dir"]).strip():
        errors.append("Data directory cannot be empty.")
    else:
        try:
            Path(s["data_dir"]).expanduser().mkdir(
                parents=True, exist_ok=True
            )
        except OSError as exc:
            errors.append(f"Cannot use data directory: {exc}")

    return errors
