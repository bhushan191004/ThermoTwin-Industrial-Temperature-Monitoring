"""Statistics and report generation for stored CSV data."""
from __future__ import annotations

from datetime import datetime
from html import escape

import pandas as pd


def format_duration(td: pd.Timedelta) -> str:
    total = int(td.total_seconds())
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def channel_stats(df: pd.DataFrame, channels: list[str]) -> pd.DataFrame:
    rows = []

    for ch in channels:
        series = df[ch]
        valid = series.dropna()

        row = {
            "Channel": ch,
            "Samples": len(series),
            "Valid": len(valid),
            "Missing": len(series) - len(valid)
        }

        if valid.empty:
            row.update({
                "Min (°C)": None,
                "Min at": "—",
                "Max (°C)": None,
                "Max at": "—",
                "Average (°C)": None,
                "Difference (°C)": None
            })
        else:
            i_min = valid.idxmin()
            i_max = valid.idxmax()

            row.update({
                "Min (°C)": round(float(valid.min()), 2),
                "Min at": df.loc[i_min, "Timestamp"].strftime(
                    "%d-%m-%Y %H:%M:%S"
                ),
                "Max (°C)": round(float(valid.max()), 2),
                "Max at": df.loc[i_max, "Timestamp"].strftime(
                    "%d-%m-%Y %H:%M:%S"
                ),
                "Average (°C)": round(float(valid.mean()), 2),
                "Difference (°C)": round(
                    float(valid.max() - valid.min()), 2
                )
            })

        rows.append(row)

    return pd.DataFrame(rows)


def build_report_html(
    filename: str,
    df: pd.DataFrame,
    stats: pd.DataFrame
) -> str:
    start = df["Timestamp"].iloc[0]
    end = df["Timestamp"].iloc[-1]

    table = stats.to_html(index=False, na_rep="—", border=0)

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Report - {escape(filename)}</title>
<style>
body {{
    font-family: Segoe UI, Arial, sans-serif;
    margin: 32px;
    color: #111;
}}
h1 {{ font-size: 22px; }}
table {{
    border-collapse: collapse;
    margin-top: 12px;
}}
th, td {{
    border: 1px solid #bbb;
    padding: 6px 10px;
    font-size: 13px;
    text-align: right;
}}
th {{ background: #e8eef7; }}
td:first-child, th:first-child {{ text-align: left; }}
</style>
</head>
<body>

<h1>4-Channel Digital Temperature Logger - Analysis Report</h1>

<p>
<b>File:</b> {escape(filename)}<br>
<b>Generated:</b> {datetime.now():%d-%m-%Y %H:%M:%S}<br>
<b>Recording start:</b> {start:%d-%m-%Y %H:%M:%S}<br>
<b>Recording end:</b> {end:%d-%m-%Y %H:%M:%S}<br>
<b>Duration:</b> {format_duration(end - start)}<br>
<b>Rows:</b> {len(df)}
</p>

{table}

<p style="margin-top:20px;font-size:12px;color:#555">
Blank/missing readings (sensor faults or disabled channels)
are excluded from the statistics.
</p>

</body>
</html>"""