"""Plotly figure builders shared by graph pages."""

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from config import CHANNEL_COLORS

_GRID = "#1f2d47"


def _style(fig, height, title=None, uirevision=None):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#0f1a2e",
        height=height,
        margin=dict(l=10, r=10, t=50 if title else 20, b=10),
        hovermode="x unified",
        title=title,
        uirevision=uirevision,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        )
    )

    fig.update_xaxes(gridcolor=_GRID, title_text="Time")
    fig.update_yaxes(
        gridcolor=_GRID,
        title_text="Temperature (°C)"
    )

    return fig


def line_figure(
    df,
    channels,
    markers=False,
    title=None,
    height=420,
    uirevision=None
):
    fig = go.Figure()

    for ch in channels:
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df[ch],
                name=ch,
                mode="lines+markers" if markers else "lines",
                line=dict(color=CHANNEL_COLORS[ch], width=2),
                connectgaps=False,
                hovertemplate="%{y:.2f} °C"
            )
        )

    return _style(fig, height, title, uirevision)


def stacked_figure(df, channels):
    n = len(channels)

    fig = make_subplots(
        rows=n,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=channels
    )

    for i, ch in enumerate(channels, start=1):
        fig.add_trace(
            go.Scatter(
                x=df["Timestamp"],
                y=df[ch],
                name=ch,
                line=dict(color=CHANNEL_COLORS[ch], width=2),
                connectgaps=False
            ),
            row=i,
            col=1
        )

    _style(fig, max(320, 230 * n), None, None)

    fig.update_layout(showlegend=False)
    fig.update_xaxes(title_text=None)
    fig.update_xaxes(title_text="Time", row=n, col=1)

    return fig


def diff_figure(timestamps, diff, label):
    fig = go.Figure(
        go.Scatter(
            x=timestamps,
            y=diff,
            name=label,
            line=dict(color="#e2e8f0", width=2),
            connectgaps=False
        )
    )

    _style(fig, 300, f"Difference: {label}", None)
    fig.update_yaxes(title_text="Difference (°C)")

    return fig