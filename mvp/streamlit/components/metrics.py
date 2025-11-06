"""
Reusable metric components
"""

import streamlit as st
from typing import Optional


def display_kpi_metrics(
    title: str,
    value: str,
    delta: Optional[str] = None,
    delta_color: str = "normal"
):
    """
    Display a KPI metric card

    Args:
        title: Metric title
        value: Metric value
        delta: Optional delta value
        delta_color: Color for delta (normal, inverse, off)
    """
    st.metric(
        label=title,
        value=value,
        delta=delta,
        delta_color=delta_color
    )


def display_stat_box(label: str, value: any, icon: str = "📊"):
    """
    Display a simple stat box

    Args:
        label: Label text
        value: Value to display
        icon: Icon emoji
    """
    st.markdown(
        f"""
        <div style="
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            text-align: center;
        ">
            <div style="font-size: 2rem;">{icon}</div>
            <div style="font-size: 2rem; font-weight: bold; margin: 0.5rem 0;">
                {value}
            </div>
            <div style="color: #666; font-size: 0.9rem;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
