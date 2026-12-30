"""Application settings."""

import platform
import shutil
import sys

from copy import deepcopy
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from config import (
    BASE_DIR,
    CHANNEL_NAMES,
    MODES,
    SETTINGS_FILE,
    THERMOCOUPLE_TYPES,
    WINDOW_OPTIONS,
    save_settings,
    validate_settings
)

from services.runtime import get_service

svc = get_service()

cur = svc.get_settings()

st.subheader("Settings")

with st.form("settings_form"):

    st.markdown("##### Mode, sampling and logging")

    a, b = st.columns(2)

    mode = a.selectbox(
        "Operating mode",
        MODES,
        index=MODES.index(cur["mode"])
    )

    tc = b.selectbox(
        "Thermocouple type",
        THERMOCOUPLE_TYPES,
        index=THERMOCOUPLE_TYPES.index(cur["thermocouple_type"])
    )

    sampling = a.number_input(
        "Sampling interval (s)",
        min_value=0.5,
        max_value=60.0,
        value=float(cur["sampling_interval_s"]),
        step=0.5
    )

    logging_s = b.number_input(
        "CSV logging interval (s)",
        min_value=1.0,
        max_value=3600.0,
        value=float(cur["logging_interval_s"]),
        step=1.0
    )

    st.markdown("##### Storage")

    data_dir = st.text_input(
        "Data storage directory",
        cur["data_dir"]
    )

    pattern = st.text_input(
        "File name pattern",
        cur["file_pattern"]
    )

    st.markdown("##### Channels")

    cols = st.columns(4)

    enabled = {
        ch: cols[i % 4].checkbox(
            f"{ch} enabled",
            value=cur["channels_enabled"][ch]
        )
        for i, ch in enumerate(CHANNEL_NAMES)
    }

    st.markdown("##### Temperature alarm limits (°C)")

    low, high = {}, {}

    for ch in CHANNEL_NAMES:

        c1, c2 = st.columns(2)

        low[ch] = c1.number_input(
            f"{ch} low limit",
            min_value=-250.0,
            max_value=1800.0,
            value=float(cur["alarm_low"][ch]),
            step=1.0
        )

        high[ch] = c2.number_input(
            f"{ch} high limit",
            min_value=-250.0,
            max_value=1800.0,
            value=float(cur["alarm_high"][ch]),
            step=1.0
        )

    st.markdown("##### Graph preferences")

    g1, g2, g3 = st.columns(3)

    window = g1.selectbox(
        "Default live window",
        WINDOW_OPTIONS,
        index=WINDOW_OPTIONS.index(cur["graph_window_minutes"])
    )

    max_pts = g2.number_input(
        "Maximum graph points",
        min_value=50,
        max_value=5000,
        value=int(cur["graph_max_points"]),
        step=50
    )

    markers = g3.checkbox(
        "Show markers",
        value=cur["graph_markers"]
    )

    st.markdown("##### Simulation test tool")

    fault_options = ["None", *CHANNEL_NAMES]

    fault = st.selectbox(
        "Simulate a sensor fault",
        fault_options,
        index=fault_options.index(cur["simulate_fault_channel"])
    )

    submitted = st.form_submit_button("Apply settings")

if submitted:

    new = deepcopy(cur)

    new.update({
        "mode": mode,
        "thermocouple_type": tc,
        "sampling_interval_s": float(sampling),
        "logging_interval_s": float(logging_s),
        "data_dir": data_dir.strip(),
        "file_pattern": pattern.strip(),
        "channels_enabled": enabled,
        "alarm_low": low,
        "alarm_high": high,
        "graph_window_minutes": int(window),
        "graph_max_points": int(max_pts),
        "graph_markers": bool(markers),
        "simulate_fault_channel": fault
    })

    errors = validate_settings(new)

    if errors:

        for error in errors:
            st.error(error)

    else:

        ok, notes = svc.apply_settings(new)

        if ok:

            save_settings(new)

            st.success("Settings applied and saved.")

        else:

            st.error("Settings were NOT applied.")

        for note in notes:
            st.info(note)

st.caption(
    "Thermocouple configuration will be applied to the "
    "MAX31856 hardware when hardware integration is implemented."
)

st.markdown("##### System Information")

snap = svc.state.snapshot()

data_path = Path(cur["data_dir"]).expanduser()

usage = shutil.disk_usage(
    data_path if data_path.exists() else BASE_DIR
)

info = {
    "Platform": platform.platform(),
    "Python": sys.version.split()[0],
    "Streamlit": st.__version__,
    "Host name": platform.node(),
    "Current mode": snap["mode"],
    "Acquisition thread running": svc.is_alive(),
    "Data directory": str(data_path),
    "Free disk space": f"{usage.free / 1e9:.1f} GB",
    "Settings file": str(SETTINGS_FILE),
    "Server time": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
}

st.dataframe(
    pd.DataFrame({
        "Item": list(info.keys()),
        "Value": [str(v) for v in info.values()]
    }),
    hide_index=True
)