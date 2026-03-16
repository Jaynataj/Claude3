import streamlit as st
import pandas as pd
from utils.charts import bar_chart, pie_chart, histogram, kpi_row
from utils.data_processing import format_currency


def render(guests: pd.DataFrame, reservations: pd.DataFrame):
    st.header("Guest Analytics")

    # KPIs
    total_guests = len(guests)
    repeat_guests = guests["is_repeat"].sum()
    avg_rating = guests["rating"].mean()
    avg_spent = guests["total_spent"].mean()

    kpi_row([
        {"label": "Total Guests", "value": f"{total_guests:,}"},
        {"label": "Repeat Guests", "value": f"{int(repeat_guests)}", "delta": f"{repeat_guests/total_guests*100:.0f}%"},
        {"label": "Avg Rating", "value": f"{avg_rating:.1f} / 5.0"},
        {"label": "Avg Spend/Guest", "value": format_currency(avg_spent)},
    ])

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        country_counts = guests["country"].value_counts().head(10).reset_index()
        country_counts.columns = ["country", "guests"]
        bar_chart(country_counts, "country", "guests", "Top Guest Countries")

    with col2:
        type_counts = guests["guest_type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        pie_chart(type_counts, "type", "count", "Guest Types")

    col3, col4 = st.columns(2)

    with col3:
        repeat_data = pd.DataFrame({
            "category": ["Repeat", "New"],
            "count": [int(repeat_guests), total_guests - int(repeat_guests)]
        })
        pie_chart(repeat_data, "category", "count", "Repeat vs New Guests")

    with col4:
        histogram(guests, "rating", "Rating Distribution", nbins=10)

    # Top spenders
    st.subheader("Top Guests by Spend")
    top_spenders = guests.nlargest(10, "total_spent")[["name", "country", "guest_type", "total_stays", "total_spent", "rating"]]
    st.dataframe(top_spenders, use_container_width=True, hide_index=True)

    # Guest country from reservations
    st.subheader("Booking Origins")
    booking_countries = reservations["country"].value_counts().head(10).reset_index()
    booking_countries.columns = ["country", "bookings"]
    bar_chart(booking_countries, "country", "bookings", "Bookings by Guest Country")
