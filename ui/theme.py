"""Dashboard styling, status header and temperature cards."""

import platform
from datetime import datetime
from html import escape

import streamlit as st

from config import APP_TITLE, CHANNEL_COLORS, CHANNEL_NAMES
from services.runtime import get_service


_CSS = """
.stApp { background: #0b1220; }
header[data-testid="stHeader"] { background: transparent; }
.block-container {
    padding-top: 1rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}
.stButton > button, .stDownloadButton > button {
    width: 100%;
    min-height: 3rem;
    border-radius: 12px;
    font-weight: 600;
    border: 1px solid #2a3b5c;
}
.scada-header {
    background: linear-gradient(135deg,#131c2e,#0f1a2e);
    border: 1px solid #22314f;
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 12px;
}
.scada-title {
    font-size: 1.45rem;
    font-weight: 700;
    color: #e6edf7;
}
.scada-clock {
    font-family: Consolas, monospace;
    color: #9fb3d1;
}
.badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 10px;
}
.badge {
    padding: 4px 10px;
    border-radius: 999px;
    font-size: .75rem;
    font-weight: 700;
}
.b-ok { background: #0f2f22; color: #34d399; }
.b-warn { background: #3a2a0b; color: #fbbf24; }
.b-bad { background: #3b1219; color: #f87171; }
.b-idle { background: #1b2740; color: #9fb3d1; }

.card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit,minmax(230px,1fr));
    gap: 14px;
    margin: 8px 0 14px;
}
.ch-card {
    background: #131c2e;
    border: 1px solid #22314f;
    border-left: 6px solid var(--ch);
    border-radius: 16px;
    padding: 16px 18px;
}
.ch-card.alarm {
    border-color: #ef4444;
}
.ch-head {
    display: flex;
    justify-content: space-between;
}
.ch-name {
    color: var(--ch);
    font-weight: 800;
    font-size: 1.1rem;
}
.ch-value {
    font-family: Consolas, monospace;
    font-size: 2.6rem;
    font-weight: 700;
    color: #f1f5f9;
}
.ch-unit {
    font-size: 1.1rem;
    color: #9fb3d1;
}
.ch-meta {
    color: #8aa0c2;
    font-size: .8rem;
    margin-top: 4px;
}
"""


def inject_css():
    st.markdown(
        "<style>" + _CSS + "</style>",
        unsafe_allow_html=True
    )


def _badge(text, kind):
    return f'<span class="badge {kind}">{escape(text)}</span>'


@st.fragment(run_every=1)
def render_header():

    snap = get_service().state.snapshot()
    now = datetime.now()

    badges = []

    mode_labels = {
        "SIMULATION": ("SIMULATION MODE", "b-warn"),
        "THERMOTWIN": ("THERMOTWIN MODE", "b-ok"),
        "HARDWARE": ("HARDWARE MODE", "b-ok")
    }
    mode_label, mode_kind = mode_labels.get(
        snap["mode"], (snap["mode"] + " MODE", "b-idle")
    )
    badges.append(_badge(mode_label, mode_kind))

    badges.append(
        _badge(f"SYSTEM ONLINE · {platform.node()}", "b-ok")
    )

    latest = snap["latest"]

    if latest is None:
        badges.append(_badge("SENSORS: NO DATA", "b-idle"))
    else:
        enabled = [
            s for s in latest["status"].values()
            if s != "DISABLED"
        ]
        connected = sum(
            1 for s in enabled
            if s in ("OK", "LOW", "NORMAL", "WARNING", "CRITICAL")
        )
        badges.append(
            _badge(
                f"SENSORS {connected}/{len(enabled)} ONLINE",
                "b-ok" if connected == len(enabled) else "b-bad"
            )
        )

    badges.append(
        _badge(
            "ACQUISITION RUNNING" if snap["acquiring"]
            else "ACQUISITION STOPPED",
            "b-ok" if snap["acquiring"] else "b-idle"
        )
    )

    badges.append(
        _badge(
            f"LOGGING ON · {snap['rows_logged']} rows"
            if snap["logging"] else "LOGGING OFF",
            "b-ok" if snap["logging"] else "b-idle"
        )
    )

    if snap["last_error"]:
        badges.append(_badge(snap["last_error"], "b-bad"))

    st.markdown(
        '<div class="scada-header">'
        '<div style="display:flex;justify-content:space-between;'
        'flex-wrap:wrap;gap:8px;align-items:center">'
        f'<div class="scada-title">🌡️ {escape(APP_TITLE)}</div>'
        f'<div class="scada-clock">{now:%d-%m-%Y %H:%M:%S}</div>'
        '</div>'
        f'<div class="badge-row">{"".join(badges)}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def _card(ch, cfg, latest, acquiring):

    color = CHANNEL_COLORS[ch]
    value_txt = "--"
    meta = "Last update: --"
    cls = ""
    pill = ("NO DATA", "b-idle")
    tag = ""

    if not cfg["channels_enabled"].get(ch, True):
        pill = ("DISABLED", "b-idle")

    elif latest is not None:
        status = latest["status"].get(ch, "")
        ts = latest["timestamp"].strftime("%H:%M:%S")
        meta = f"Last update: {ts}"

        if latest["source"] == "SIMULATION":
            tag = _badge("SIMULATED", "b-warn")

        if status.startswith("FAULT"):
            pill, cls = ("SENSOR FAULT", "b-bad"), "alarm"
            meta = f"{escape(status)} ? {ts}"

        elif status in ("OK", "LOW", "NORMAL", "WARNING", "CRITICAL"):
            v = latest["values"].get(ch)

            if v is not None:
                value_txt = f"{v:.2f}"

            status_display = {
                "OK": ("CONNECTED", "b-ok"),
                "LOW": ("LOW TEMP", "b-warn"),
                "NORMAL": ("NORMAL", "b-ok"),
                "WARNING": ("WARNING", "b-warn"),
                "CRITICAL": ("CRITICAL", "b-bad")
            }

            pill = status_display[status]

            if status == "CRITICAL":
                cls = "alarm"

            if not acquiring:
                pill, cls = ("STOPPED - LAST VALUE", "b-idle"), "stale"

        elif status == "DISABLED":
            pill = ("DISABLED", "b-idle")

        else:
            pill = ("WAITING", "b-idle")

    unit = '<span class="ch-unit">?C</span>' if value_txt != "--" else ""

    return (
        f'<div class="ch-card {cls}" style="--ch:{color}">'
        f'<div class="ch-head"><span class="ch-name">{ch}</span>{tag}</div>'
        f'<div class="ch-value">{value_txt}{unit}</div>'
        f'{_badge(*pill)}'
        f'<div class="ch-meta">Thermocouple: Type '
        f'{escape(cfg["thermocouple_type"])}</div>'
        f'<div class="ch-meta">{meta}</div></div>'
    )


@st.fragment(run_every=1)
def render_cards():

    svc = get_service()

    snap = svc.state.snapshot()
    cfg = svc.get_settings()

    cards = "".join(
        _card(ch, cfg, snap["latest"], snap["acquiring"])
        for ch in CHANNEL_NAMES
    )

    st.markdown(
        f'<div class="card-grid">{cards}</div>',
        unsafe_allow_html=True
    )