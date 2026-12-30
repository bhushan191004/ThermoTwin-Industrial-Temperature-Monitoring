"""Live temperature graph."""

import pandas as pd
import streamlit as st

from config import CHANNEL_NAMES, WINDOW_OPTIONS
from services.runtime import get_service
from ui.charts import line_figure

svc = get_service()
cfg = svc.get_settings()

st.subheader("Live Temperature Trend")

col_a, col_b, col_c, col_d = st.columns([3, 2, 2, 2])

channels = col_a.multiselect(
    "Channels",
    CHANNEL_NAMES,
    default=[
        c for c in CHANNEL_NAMES
        if cfg["channels_enabled"].get(c, True)
    ]
)

window_min = col_b.selectbox(
    "Time window",
    WINDOW_OPTIONS,
    index=WINDOW_OPTIONS.index(cfg["graph_window_minutes"])
)

paused = col_c.toggle("Pause graph")

if col_d.button("Clear graph"):
    svc.state.clear_history()
    st.session_state.pop("frozen_df", None)
    st.rerun()


@st.fragment(run_every=1)
def live_plot(channels, window_min, paused):

    if paused and st.session_state.get("frozen_df") is not None:
        df = st.session_state["frozen_df"]
    else:
        df = svc.state.history_frame()
        st.session_state["frozen_df"] = df

    if not channels:
        st.info("Select at least one channel.")
        return

    if df.empty:
        st.info("Start acquisition from the Home page.")
        return

    end = df["Timestamp"].iloc[-1]

    df = df[
        df["Timestamp"] >= end - pd.Timedelta(minutes=window_min)
    ]

    if len(df) > cfg["graph_max_points"]:
        step = -(-len(df) // cfg["graph_max_points"])
        df = df.iloc[::step]

    st.caption(
        "⚠️ SIMULATION DATA"
        if df["Source"].iloc[-1] == "SIMULATION"
        else "Hardware data"
    )

    if paused:
        st.caption("Graph paused. Data collection continues.")

    fig = line_figure(
        df,
        channels,
        markers=cfg["graph_markers"],
        height=460,
        uirevision="live"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"scrollZoom": True, "displaylogo": False}
    )

    rows = []

    for ch in channels:
        s = df[ch].dropna()

        rows.append({
            "Channel": ch,
            "Current (°C)": f"{s.iloc[-1]:.2f}" if len(s) else "—",
            "Minimum (°C)": f"{s.min():.2f}" if len(s) else "—",
            "Maximum (°C)": f"{s.max():.2f}" if len(s) else "—"
        })

    st.dataframe(pd.DataFrame(rows), hide_index=True)


live_plot(channels, window_min, paused)