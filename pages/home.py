"""Home dashboard."""

import streamlit as st

from services.runtime import get_service
from ui.theme import render_cards

svc = get_service()
snap = svc.state.snapshot()

if snap["mode"] == "SIMULATION":
    st.warning(
        "SIMULATION MODE - All readings are generated, "
        "not actual sensor measurements.",
        icon="⚠️"
    )

render_cards()

st.subheader("Acquisition Controls")

c1, c2, c3, c4 = st.columns(4)

with c1:
    if st.button(
        "▶ Start Acquisition",
        disabled=snap["acquiring"]
    ):
        svc.start_acquisition()
        st.rerun()

with c2:
    if st.button(
        "⏹ Stop Acquisition",
        disabled=not snap["acquiring"]
    ):
        svc.stop_acquisition()
        st.rerun()

with c3:
    if st.button(
        "⏺ Start Logging",
        disabled=snap["logging"] or not snap["acquiring"]
    ):
        msg = svc.start_logging()

        if msg:
            st.error(msg)
        else:
            st.rerun()

with c4:
    if st.button(
        "⏸ Stop Logging",
        disabled=not snap["logging"]
    ):
        svc.stop_logging()
        st.rerun()

st.caption(
    "Acquisition reads temperatures. Logging saves readings "
    "to CSV. Stopping logging does not stop acquisition."
)

if snap["current_file"]:
    st.caption(f"Current file: {snap['current_file']}")