import streamlit as st

st.set_page_config(
    page_title="StayFlexi Analytics Dashboard",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

from auth import render_login_form
from sample_data import get_sample_reservations, get_sample_rooms, get_sample_revenue, get_sample_guests
from pages import overview, bookings, revenue, guests


def main():
    st.title("StayFlexi Hotel Analytics Dashboard")

    # Sidebar: Data source toggle
    st.sidebar.title("Navigation")
    data_mode = st.sidebar.toggle("Use Live API", value=False)

    if data_mode:
        is_logged_in = render_login_form()
        if not is_logged_in:
            st.info("Please log in via the sidebar to access live data, or switch to Demo mode.")
            return

        # Live API mode
        from api_client import StayFlexiClient
        try:
            client = StayFlexiClient(st.session_state["auth_token"])
            reservations_df = client.get_reservations()
            rooms_df = client.get_rooms()
            revenue_df = client.get_revenue_summary()
            guests_df = client.get_guests()
        except Exception as e:
            st.error(f"Failed to load data: {e}")
            st.info("Falling back to demo data.")
            data_mode = False

    if not data_mode:
        st.sidebar.info("Using demo data")
        reservations_df = get_sample_reservations()
        rooms_df = get_sample_rooms()
        revenue_df = get_sample_revenue()
        guests_df = get_sample_guests()

    # Page navigation
    page = st.sidebar.radio(
        "Dashboard",
        ["Overview", "Bookings", "Revenue", "Guests"],
        index=0,
    )

    st.sidebar.divider()
    st.sidebar.caption("StayFlexi Analytics v1.0 | Hotel ID: 34136")

    if page == "Overview":
        overview.render(reservations_df, revenue_df, rooms_df)
    elif page == "Bookings":
        bookings.render(reservations_df)
    elif page == "Revenue":
        revenue.render(revenue_df, reservations_df)
    elif page == "Guests":
        guests.render(guests_df, reservations_df)


if __name__ == "__main__":
    main()
