import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd


def kpi_card(label: str, value: str, delta: str = None, delta_color: str = "normal"):
    """Render a KPI metric card."""
    st.metric(label=label, value=value, delta=delta, delta_color=delta_color)


def kpi_row(metrics: list[dict]):
    """Render a row of KPI cards. Each dict has: label, value, delta (optional)."""
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            kpi_card(m["label"], m["value"], m.get("delta"), m.get("delta_color", "normal"))


def line_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = None):
    fig = px.line(df, x=x, y=y, title=title, color=color)
    fig.update_layout(hovermode="x unified", height=400)
    st.plotly_chart(fig, use_container_width=True)


def bar_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = None, barmode: str = "group"):
    fig = px.bar(df, x=x, y=y, title=title, color=color, barmode=barmode)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)


def pie_chart(df: pd.DataFrame, names: str, values: str, title: str):
    fig = px.pie(df, names=names, values=values, title=title, hole=0.4)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)


def area_chart(df: pd.DataFrame, x: str, y: str, title: str, color: str = None):
    fig = px.area(df, x=x, y=y, title=title, color=color)
    fig.update_layout(hovermode="x unified", height=400)
    st.plotly_chart(fig, use_container_width=True)


def histogram(df: pd.DataFrame, x: str, title: str, nbins: int = 20, color: str = None):
    fig = px.histogram(df, x=x, title=title, nbins=nbins, color=color)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
