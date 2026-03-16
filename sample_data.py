import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

ROOM_TYPES = ["Standard", "Deluxe", "Suite", "Premium", "Family"]
BOOKING_SOURCES = ["Direct", "Booking.com", "Expedia", "MakeMyTrip", "Agoda", "Walk-in"]
COUNTRIES = ["India", "USA", "UK", "Germany", "Australia", "Japan", "Canada", "France", "UAE", "Singapore"]
PAYMENT_STATUSES = ["Paid", "Pending", "Partial", "Refunded"]
GUEST_TYPES = ["Business", "Leisure", "Group", "Corporate"]


def _date_range(days_back=90):
    end = datetime.now()
    start = end - timedelta(days=days_back)
    return start, end


def get_sample_reservations(days_back=90) -> pd.DataFrame:
    start, end = _date_range(days_back)
    n = days_back * 3  # ~3 bookings per day

    dates = [start + timedelta(days=random.randint(0, days_back)) for _ in range(n)]
    data = {
        "booking_id": [f"BK{10000 + i}" for i in range(n)],
        "guest_name": [f"Guest {i}" for i in range(n)],
        "check_in": dates,
        "check_out": [d + timedelta(days=random.randint(1, 5)) for d in dates],
        "room_type": [random.choice(ROOM_TYPES) for _ in range(n)],
        "room_number": [random.randint(101, 350) for _ in range(n)],
        "booking_source": [random.choice(BOOKING_SOURCES) for _ in range(n)],
        "status": np.random.choice(["Confirmed", "Checked-in", "Checked-out", "Cancelled"], n, p=[0.3, 0.2, 0.4, 0.1]),
        "total_amount": np.round(np.random.uniform(2000, 25000, n), 2),
        "payment_status": [random.choice(PAYMENT_STATUSES) for _ in range(n)],
        "guests_count": [random.randint(1, 4) for _ in range(n)],
        "country": [random.choice(COUNTRIES) for _ in range(n)],
    }
    df = pd.DataFrame(data)
    df["check_in"] = pd.to_datetime(df["check_in"])
    df["check_out"] = pd.to_datetime(df["check_out"])
    df["nights"] = (df["check_out"] - df["check_in"]).dt.days
    df["rate_per_night"] = np.round(df["total_amount"] / df["nights"], 2)
    return df.sort_values("check_in").reset_index(drop=True)


def get_sample_rooms() -> pd.DataFrame:
    rooms = []
    room_num = 101
    for room_type in ROOM_TYPES:
        count = random.randint(10, 30)
        for _ in range(count):
            rooms.append({
                "room_number": room_num,
                "room_type": room_type,
                "status": np.random.choice(["Occupied", "Available", "Maintenance", "Blocked"], p=[0.5, 0.35, 0.1, 0.05]),
                "floor": (room_num // 100),
                "base_price": {"Standard": 3000, "Deluxe": 5000, "Suite": 10000, "Premium": 7500, "Family": 6000}[room_type],
            })
            room_num += 1
    return pd.DataFrame(rooms)


def get_sample_revenue(days_back=90) -> pd.DataFrame:
    start, _ = _date_range(days_back)
    dates = [start + timedelta(days=i) for i in range(days_back)]
    data = {
        "date": dates,
        "room_revenue": np.round(np.random.uniform(50000, 200000, days_back), 2),
        "fnb_revenue": np.round(np.random.uniform(5000, 30000, days_back), 2),
        "other_revenue": np.round(np.random.uniform(1000, 10000, days_back), 2),
        "total_rooms_sold": [random.randint(30, 80) for _ in range(days_back)],
        "available_rooms": [100] * days_back,
    }
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df["total_revenue"] = df["room_revenue"] + df["fnb_revenue"] + df["other_revenue"]
    df["adr"] = np.round(df["room_revenue"] / df["total_rooms_sold"], 2)
    df["occupancy_rate"] = np.round(df["total_rooms_sold"] / df["available_rooms"] * 100, 1)
    df["revpar"] = np.round(df["room_revenue"] / df["available_rooms"], 2)
    return df


def get_sample_guests() -> pd.DataFrame:
    n = 200
    data = {
        "guest_id": [f"G{5000 + i}" for i in range(n)],
        "name": [f"Guest {i}" for i in range(n)],
        "email": [f"guest{i}@example.com" for i in range(n)],
        "country": [random.choice(COUNTRIES) for _ in range(n)],
        "guest_type": [random.choice(GUEST_TYPES) for _ in range(n)],
        "total_stays": [random.randint(1, 15) for _ in range(n)],
        "total_spent": np.round(np.random.uniform(2000, 100000, n), 2),
        "rating": np.round(np.random.uniform(3.0, 5.0, n), 1),
        "is_repeat": np.random.choice([True, False], n, p=[0.35, 0.65]),
    }
    return pd.DataFrame(data)
