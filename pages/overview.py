import streamlit as st
import pandas as pd
from utils.charts import kpi_row, line_chart, pie_chart, bar_chart
from utils.data_processing import format_currency, format_percentage


def render(reservations: pd.DataFrame, revenue: pd.DataFrame, rooms: pd.DataFrame):
    st.header("Dashboard Overview")

    # KPI calculations
    total_bookings = len(reservations)
    total_revenue = revenue["total_revenue"].sum()
    avg_occupancy = revenue["occupancy_rate"].mean()
    avg_adr = revenue["adr"].mean()
    cancelled = len(reservations[reservations["status"] == "Cancelled"])
    avg_stay = reservations["nights"].mean()

    kpi_row([
        {"label": "Total Bookings", "value": f"{total_bookings:,}"},
        {"label": "Total Revenue", "value": format_currency(total_revenue)},
        {"label": "Avg Occupancy", "value": format_percentage(avg_occupancy)},
        {"label": "Avg Daily Rate", "value": format_currency(avg_adr)},
    ])

    st.divider()

    kpi_row([
        {"label": "Avg RevPAR", "value": format_currency(revenue["revpar"].mean())},
        {"label": "Cancellations", "value": f"{cancelled}", "delta": f"-{cancelled/total_bookings*100:.1f}%", "delta_color": "inverse"},
        {"label": "Avg Stay (nights)", "value": f"{avg_stay:.1f}"},
        {"label": "Total Rooms", "value": f"{len(rooms)}"},
    ])

    st.divider()

    # Charts
    col1, col2 = st.columns(2)

    with col1:
        daily_bookings = reservations.groupby(reservations["check_in"].dt.date).size().reset_index(name="bookings")
        daily_bookings.columns = ["date", "bookings"]
        line_chart(daily_bookings, "date", "bookings", "Bookings Trend")

    with col2:
        source_counts = reservations["booking_source"].value_counts().reset_index()
        source_counts.columns = ["source", "count"]
        pie_chart(source_counts, "source", "count", "Bookings by Source")

    col3, col4 = st.columns(2)

    with col3:
        line_chart(revenue, "date", "total_revenue", "Daily Revenue")

    with col4:
        room_status = rooms["status"].value_counts().reset_index()
        room_status.columns = ["status", "count"]
        pie_chart(room_status, "status", "count", "Room Status")
