import requests
import pandas as pd
import streamlit as st
from config import API_BASE_URL, ENDPOINTS, HOTEL_ID
from auth import get_session_headers


class StayFlexiClient:
    """API client for StayFlexi hotel management platform."""

    def __init__(self, token: str):
        self.session = requests.Session()
        self.session.headers.update(get_session_headers(token))
        self.base_url = API_BASE_URL
        self.hotel_id = HOTEL_ID

    def _get(self, endpoint_key: str, params: dict = None) -> dict:
        """Make a GET request to a configured endpoint."""
        path = ENDPOINTS.get(endpoint_key, endpoint_key)
        url = f"{self.base_url}{path}"
        try:
            resp = self.session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.HTTPError as e:
            if resp.status_code == 401:
                st.session_state.clear()
                raise Exception("Session expired. Please log in again.")
            raise Exception(f"API error ({resp.status_code}): {e}")
        except requests.exceptions.ConnectionError:
            raise Exception("Cannot connect to StayFlexi API.")
        except Exception as e:
            raise Exception(f"Request failed: {e}")

    def get_reservations(self, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Fetch reservations for the hotel."""
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        data = self._get("reservations", params)
        return pd.DataFrame(data if isinstance(data, list) else data.get("reservations", []))

    def get_rooms(self) -> pd.DataFrame:
        """Fetch room inventory and status."""
        data = self._get("rooms")
        return pd.DataFrame(data if isinstance(data, list) else data.get("rooms", []))

    def get_revenue_summary(self, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Fetch revenue summary data."""
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        data = self._get("revenue", params)
        return pd.DataFrame(data if isinstance(data, list) else data.get("revenue", []))

    def get_guests(self) -> pd.DataFrame:
        """Fetch guest data."""
        data = self._get("guests")
        return pd.DataFrame(data if isinstance(data, list) else data.get("guests", []))

    def get_dashboard_data(self) -> dict:
        """Fetch dashboard summary data."""
        return self._get("dashboard")
