import os
from dotenv import load_dotenv

load_dotenv()

STAYFLEXI_EMAIL = os.getenv("STAYFLEXI_EMAIL", "")
STAYFLEXI_PASSWORD = os.getenv("STAYFLEXI_PASSWORD", "")
HOTEL_ID = os.getenv("HOTEL_ID", "34136")
API_BASE_URL = os.getenv("API_BASE_URL", "https://app.stayflexi.com")

# API endpoint paths (update these once actual endpoints are discovered)
ENDPOINTS = {
    "login": "/api/auth/login",
    "reservations": f"/api/hotels/{HOTEL_ID}/reservations",
    "rooms": f"/api/hotels/{HOTEL_ID}/rooms",
    "revenue": f"/api/hotels/{HOTEL_ID}/revenue",
    "guests": f"/api/hotels/{HOTEL_ID}/guests",
    "dashboard": f"/api/hotels/{HOTEL_ID}/dashboard",
}
