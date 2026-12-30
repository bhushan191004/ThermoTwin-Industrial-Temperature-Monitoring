"""CSV file manager."""

from pathlib import Path

import pandas as pd
import streamlit as st

from services.data_logger import (
    channels_in,
    delete_file_safe,
    list_csv_files,
    read_bytes_safe,
    read_csv_safe
)

from services.runtime import get_service
from ui.charts import line_figure

svc = get_service()
cfg = svc.get_settings()

st.subheader("Stored Records")

flash = st.session_state.pop("flash", None)

if flash:
    st.success(flash)

files = list_csv_files(cfg["data_dir"])

st.caption(f"Folder: {cfg['data_dir']}")

if st.button("🔄 Refresh file list"):
    st.rerun()

if not files:
    st.info("No CSV files yet. Start acquisition and logging from Home.")
    st.stop()

st.dataframe(
    pd.DataFrame([{
        "File": f["name"],
        "Date modified": f["modified"].strftime("%d-%m-%Y %H:%M:%S"),
        "Size (KB)": round(f["size_kb"], 1)
    } for f in files]),
    hide_index=True
)

by_name = {f["name"]: f for f in files}

name = st.selectbox(
    "Select a file",
    list(by_name),
    key="sr_file"
)

path = by_name[name]["path"]

try:
    df = read_csv_safe(path)
except Exception as exc:
    st.error(f"Could not open {name}: {exc}")
    st.stop()

channels = channels_in(df)

if df.empty:
    st.warning("This file has no complete data rows.")
    st.stop()

m1, m2, m3 = st.columns(3)

m1.metric("Rows", len(df))

m2.metric(
    "First record",
    df["Timestamp"].iloc[0].strftime("%d-%m-%Y %H:%M:%S")
)

m3.metric(
    "Last record",
    df["Timestamp"].iloc[-1].strftime("%d-%m-%Y %H:%M:%S")
)

st.markdown("#### Data table")

st.dataframe(
    df[["Date", "Time", *channels]],
    hide_index=True
)

st.markdown("#### Graph")

shown = st.multiselect(
    "Channels",
    channels,
    default=channels,
    key="sr_channels"
)

if shown:
    st.plotly_chart(
        line_figure(df, shown, title=name, height=420),
        use_container_width=True
    )

st.markdown("#### Download")

st.download_button(
    "⬇ Download CSV",
    data=read_bytes_safe(path),
    file_name=name,
    mime="text/csv"
)

st.markdown("#### Delete file")

snap = svc.state.snapshot()

active_name = (
    Path(snap["current_file"]).name
    if snap["current_file"] else ""
)

is_active = snap["logging"] and active_name == name

if is_active:
    st.warning(
        "This file is currently being written. Stop logging before deleting."
    )

confirm = st.checkbox(
    f"Yes, permanently delete {name}",
    key=f"confirm_{name}"
)

if st.button(
    "🗑 Delete selected file",
    disabled=(not confirm) or is_active
):
    try:
        delete_file_safe(path)

        st.session_state["flash"] = f"Deleted {name}."

        st.rerun()

    except OSError as exc:
        st.error(f"Could not delete: {exc}")