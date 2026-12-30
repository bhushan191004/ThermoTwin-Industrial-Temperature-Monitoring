"""Creates one acquisition service for the entire Streamlit server."""

import streamlit as st

from config import load_settings
from services.acquisition import AcquisitionService
from services.shared_state import SharedState


@st.cache_resource
def get_service() -> AcquisitionService:
    """Keep the acquisition service alive across Streamlit reruns."""

    return AcquisitionService(
        SharedState(),
        load_settings()
    )