import streamlit as st
import pandas as pd
from utils.charts import bar_chart, line_chart, pie_chart, kpi_row
from utils.data_processing import filter_date_range, format_currency


def render(reservations: pd.DataFrame):
    st.header("Bookings & Occupancy")

    # Date range filter
    col1, col2 = st.columns(2)
    min_date = reservations["check_in"].min().date()
    max_date = reservations["check_in"].max().date()

    with col1:
        start_date = st.date_input("From", min_date, min_value=min_date, max_value=max_date)
    with col2:
        end_date = st.date_input("To", max_date, min_value=min_date, max_value=max_date)

    filtered = filter_date_range(reservations, "check_in", start_date, end_date)

    # KPIs
    confirmed = len(filtered[filtered["status"].isin(["Confirmed", "Checked-in", "Checked-out"])])
    cancelled = len(filtered[filtered["status"] == "Cancelled"])
    avg_amount = filtered["total_amount"].mean()

    kpi_row([
        {"label": "Total Bookings", "value": f"{len(filtered):,}"},
        {"label": "Confirmed", "value": f"{confirmed:,}"},
        {"label": "Cancelled", "value": f"{cancelled}", "delta": f"{cancelled}", "delta_color": "inverse"},
        {"label": "Avg Booking Value", "value": format_currency(avg_amount)},
    ])

    st.divider()

    # Aggregation selector
    agg_period = st.radio("Group by", ["Daily", "Weekly", "Monthly"], horizontal=True)
    period_map = {"Daily": "D", "Weekly": "W", "Monthly": "M"}

    daily = filtered.copy()
    daily["period"] = daily["check_in"].dt.to_period(period_map[agg_period]).dt.to_timestamp()
    grouped = daily.groupby("period").agg(
        bookings=("booking_id", "count"),
        revenue=("total_amount", "sum"),
        avg_rate=("rate_per_night", "mean"),
    ).reset_index()

    col1, col2 = st.columns(2)

    with col1:
        bar_chart(grouped, "period", "bookings", f"{agg_period} Bookings")

    with col2:
        line_chart(grouped, "period", "avg_rate", f"{agg_period} Avg Rate/Night")

    col3, col4 = st.columns(2)

    with col3:
        status_counts = filtered["status"].value_counts().reset_index()
        status_counts.columns = ["status", "count"]
        pie_chart(status_counts, "status", "count", "Booking Status")

    with col4:
        room_type_counts = filtered["room_type"].value_counts().reset_index()
        room_type_counts.columns = ["room_type", "count"]
        bar_chart(room_type_counts, "room_type", "count", "Bookings by Room Type")

    # Check-in vs Check-out
    st.subheader("Check-in vs Check-out Activity")
    checkin_daily = filtered.groupby(filtered["check_in"].dt.date).size().reset_index(name="check_ins")
    checkin_daily.columns = ["date", "check_ins"]
    checkout_daily = filtered.groupby(filtered["check_out"].dt.date).size().reset_index(name="check_outs")
    checkout_daily.columns = ["date", "check_outs"]
    activity = pd.merge(checkin_daily, checkout_daily, on="date", how="outer").fillna(0).sort_values("date")
    melted = activity.melt(id_vars="date", var_name="type", value_name="count")
    bar_chart(melted, "date", "count", "Daily Check-in / Check-out", color="type")

    # Booking details table
    with st.expander("Booking Details"):
        st.dataframe(
            filtered[["booking_id", "guest_name", "check_in", "check_out", "room_type", "status", "total_amount", "payment_status"]].sort_values("check_in", ascending=False),
            use_container_width=True,
            hide_index=True,
        )
