import streamlit as st
import pandas as pd
from utils.charts import line_chart, bar_chart, pie_chart, area_chart, kpi_row
from utils.data_processing import format_currency, format_percentage, filter_date_range


def render(revenue: pd.DataFrame, reservations: pd.DataFrame):
    st.header("Revenue & Financial Metrics")

    # Date filter
    col1, col2 = st.columns(2)
    min_date = revenue["date"].min().date()
    max_date = revenue["date"].max().date()
    with col1:
        start_date = st.date_input("From", min_date, min_value=min_date, max_value=max_date, key="rev_start")
    with col2:
        end_date = st.date_input("To", max_date, min_value=min_date, max_value=max_date, key="rev_end")

    filtered = filter_date_range(revenue, "date", start_date, end_date)

    # KPIs
    total_rev = filtered["total_revenue"].sum()
    room_rev = filtered["room_revenue"].sum()
    fnb_rev = filtered["fnb_revenue"].sum()
    avg_adr = filtered["adr"].mean()
    avg_revpar = filtered["revpar"].mean()
    avg_occ = filtered["occupancy_rate"].mean()

    kpi_row([
        {"label": "Total Revenue", "value": format_currency(total_rev)},
        {"label": "Room Revenue", "value": format_currency(room_rev)},
        {"label": "F&B Revenue", "value": format_currency(fnb_rev)},
        {"label": "Avg ADR", "value": format_currency(avg_adr)},
    ])

    kpi_row([
        {"label": "Avg RevPAR", "value": format_currency(avg_revpar)},
        {"label": "Avg Occupancy", "value": format_percentage(avg_occ)},
        {"label": "Other Revenue", "value": format_currency(filtered["other_revenue"].sum())},
        {"label": "Avg Daily Revenue", "value": format_currency(filtered["total_revenue"].mean())},
    ])

    st.divider()

    # Revenue trend
    col1, col2 = st.columns(2)
    with col1:
        rev_cols = filtered[["date", "room_revenue", "fnb_revenue", "other_revenue"]].melt(
            id_vars="date", var_name="category", value_name="amount"
        )
        area_chart(rev_cols, "date", "amount", "Revenue Breakdown Over Time", color="category")

    with col2:
        line_chart(filtered, "date", "adr", "ADR Trend")

    col3, col4 = st.columns(2)
    with col3:
        line_chart(filtered, "date", "revpar", "RevPAR Trend")

    with col4:
        line_chart(filtered, "date", "occupancy_rate", "Occupancy Rate (%)")

    # Payment status from reservations
    st.subheader("Payment Analysis")
    col5, col6 = st.columns(2)

    with col5:
        payment_counts = reservations["payment_status"].value_counts().reset_index()
        payment_counts.columns = ["status", "count"]
        pie_chart(payment_counts, "status", "count", "Payment Status Distribution")

    with col6:
        room_revenue = reservations.groupby("room_type")["total_amount"].sum().reset_index()
        room_revenue.columns = ["room_type", "revenue"]
        bar_chart(room_revenue, "room_type", "revenue", "Revenue by Room Type")
