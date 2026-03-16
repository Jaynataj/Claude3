import pandas as pd
import numpy as np


def calculate_occupancy_rate(rooms_sold: int, total_rooms: int) -> float:
    if total_rooms == 0:
        return 0.0
    return round(rooms_sold / total_rooms * 100, 1)


def calculate_adr(room_revenue: float, rooms_sold: int) -> float:
    if rooms_sold == 0:
        return 0.0
    return round(room_revenue / rooms_sold, 2)


def calculate_revpar(room_revenue: float, available_rooms: int) -> float:
    if available_rooms == 0:
        return 0.0
    return round(room_revenue / available_rooms, 2)


def aggregate_by_period(df: pd.DataFrame, date_col: str, value_col: str, period: str = "D") -> pd.DataFrame:
    """Aggregate values by time period. period: D=daily, W=weekly, M=monthly."""
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    return df.groupby(df[date_col].dt.to_period(period))[value_col].sum().reset_index()


def format_currency(value: float, currency: str = "INR") -> str:
    if currency == "INR":
        return f"\u20b9{value:,.0f}"
    return f"${value:,.0f}"


def format_percentage(value: float) -> str:
    return f"{value:.1f}%"


def filter_date_range(df: pd.DataFrame, date_col: str, start_date, end_date) -> pd.DataFrame:
    df = df.copy()
    df[date_col] = pd.to_datetime(df[date_col])
    mask = (df[date_col] >= pd.to_datetime(start_date)) & (df[date_col] <= pd.to_datetime(end_date))
    return df[mask]
