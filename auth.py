import streamlit as st
import requests
from config import API_BASE_URL, ENDPOINTS


def login(email: str, password: str) -> dict:
    """Authenticate with StayFlexi and return session data."""
    url = f"{API_BASE_URL}{ENDPOINTS['login']}"
    try:
        resp = requests.post(url, json={"email": email, "password": password}, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to StayFlexi. Check your internet connection.")
    except requests.exceptions.HTTPError as e:
        if resp.status_code == 401:
            raise Exception("Invalid email or password.")
        raise Exception(f"Login failed: {e}")
    except Exception as e:
        raise Exception(f"Login error: {e}")


def get_session_headers(token: str) -> dict:
    """Return authorization headers for API requests."""
    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def render_login_form():
    """Render the login form in the sidebar. Returns True if logged in."""
    if st.session_state.get("authenticated"):
        st.sidebar.success(f"Logged in as {st.session_state.get('user_email', '')}")
        if st.sidebar.button("Logout"):
            st.session_state.clear()
            st.rerun()
        return True

    st.sidebar.header("Login to StayFlexi")
    email = st.sidebar.text_input("Email")
    password = st.sidebar.text_input("Password", type="password")

    if st.sidebar.button("Login"):
        if not email or not password:
            st.sidebar.error("Please enter both email and password.")
            return False
        try:
            result = login(email, password)
            st.session_state["authenticated"] = True
            st.session_state["auth_token"] = result.get("token", "")
            st.session_state["user_email"] = email
            st.rerun()
        except Exception as e:
            st.sidebar.error(str(e))
            return False

    return False
