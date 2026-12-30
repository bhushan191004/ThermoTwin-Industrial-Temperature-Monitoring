"""Historical analysis of stored temperature data."""

from pathlib import Path

import streamlit as st

from config import REPORTS_DIR

from services.analysis import (
    build_report_html,
    channel_stats,
    format_duration
)

from services.data_logger import (
    channels_in,
    list_csv_files,
    read_csv_safe
)

from services.runtime import get_service

from ui.charts import (
    diff_figure,
    line_figure,
    stacked_figure
)

PLOT_CFG = {
    "scrollZoom": True,
    "displaylogo": False
}

svc = get_service()
cfg = svc.get_settings()

st.subheader("Historical Data Analysis")

files = list_csv_files(cfg["data_dir"])

if not files:
    st.info("No CSV files found. Record some data first.")
    st.stop()

name = st.selectbox(
    "CSV file",
    [f["name"] for f in files],
    key="an_file"
)

path = next(
    f["path"] for f in files
    if f["name"] == name
)

try:
    df = read_csv_safe(path)

except Exception as exc:
    st.error(f"Could not open {name}: {exc}")
    st.stop()

if df.empty:
    st.warning("This file has no complete data rows.")
    st.stop()

available = channels_in(df)

selected = st.multiselect(
    "Channels",
    available,
    default=available,
    key="an_channels"
)

if not selected:
    st.info("Select at least one channel.")
    st.stop()

start = df["Timestamp"].iloc[0]
end = df["Timestamp"].iloc[-1]

m1, m2, m3, m4 = st.columns(4)

m1.metric("Duration", format_duration(end - start))
m2.metric("Start", start.strftime("%d-%m-%Y %H:%M:%S"))
m3.metric("End", end.strftime("%d-%m-%Y %H:%M:%S"))
m4.metric("Rows", len(df))

tab1, tab2, tab3 = st.tabs([
    "All selected channels",
    "Individual channels",
    "Compare two channels"
])

with tab1:

    st.plotly_chart(
        line_figure(
            df,
            selected,
            title=name,
            height=450
        ),
        use_container_width=True,
        config=PLOT_CFG
    )

with tab2:

    st.plotly_chart(
        stacked_figure(df, selected),
        use_container_width=True,
        config=PLOT_CFG
    )

with tab3:

    if len(available) < 2:

        st.info("At least two channels are required.")

    else:

        ca, cb = st.columns(2)

        a = ca.selectbox(
            "Channel A",
            available,
            index=0
        )

        b = cb.selectbox(
            "Channel B",
            available,
            index=1
        )

        if a == b:

            st.warning("Select two different channels.")

        else:

            st.plotly_chart(
                line_figure(df, [a, b], height=380),
                use_container_width=True,
                config=PLOT_CFG
            )

            diff = df[a] - df[b]
            valid = diff.dropna()

            if valid.empty:

                st.info("No valid readings available for comparison.")

            else:

                d1, d2, d3 = st.columns(3)

                d1.metric(
                    f"Mean {a} - {b}",
                    f"{valid.mean():.2f} °C"
                )

                d2.metric(
                    "Largest difference",
                    f"{valid.abs().max():.2f} °C"
                )

                d3.metric(
                    "Final difference",
                    f"{valid.iloc[-1]:.2f} °C"
                )

                st.plotly_chart(
                    diff_figure(
                        df["Timestamp"],
                        diff,
                        f"{a} - {b}"
                    ),
                    use_container_width=True,
                    config=PLOT_CFG
                )

st.markdown("#### Statistics")

stats = channel_stats(df, selected)

st.dataframe(
    stats,
    hide_index=True
)

st.caption(
    "Missing sensor readings are excluded from statistical calculations."
)

report_html = build_report_html(
    name,
    df,
    stats
)

d1, d2, d3 = st.columns(3)

d1.download_button(
    "⬇ Statistics (CSV)",
    data=stats.to_csv(index=False).encode("utf-8"),
    file_name=f"{Path(name).stem}_stats.csv",
    mime="text/csv"
)

d2.download_button(
    "⬇ Report (HTML)",
    data=report_html.encode("utf-8"),
    file_name=f"{Path(name).stem}_report.html",
    mime="text/html"
)

if d3.button("💾 Save report in Reports folder"):

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    out = REPORTS_DIR / f"{Path(name).stem}_report.html"

    out.write_text(
        report_html,
        encoding="utf-8"
    )

    st.success(f"Saved: {out}")