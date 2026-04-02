"""Financial reports for Moraine Motel."""

from datetime import datetime, timedelta
from calendar import monthrange
from .database import get_connection


def _period_range(year: int, month: int) -> tuple[str, str]:
    _, last_day = monthrange(year, month)
    return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day:02d}"


def _quarter_range(year: int, quarter: int) -> tuple[str, str]:
    start_month = (quarter - 1) * 3 + 1
    end_month = start_month + 2
    _, last_day = monthrange(year, end_month)
    return f"{year}-{start_month:02d}-01", f"{year}-{end_month:02d}-{last_day:02d}"


def _year_range(year: int) -> tuple[str, str]:
    return f"{year}-01-01", f"{year}-12-31"


def _get_totals_by_account(conn, start: str, end: str, account_type: str) -> list[dict]:
    rows = conn.execute(
        """SELECT a.name, a.sub_type, a.tax_category,
                  SUM(t.amount) as total
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ?
             AND a.type = ?
             AND t.is_transfer = 0
           GROUP BY a.id
           ORDER BY a.sub_type, ABS(SUM(t.amount)) DESC""",
        (start, end, account_type),
    ).fetchall()
    return [dict(r) for r in rows]


# ─── P&L Report ─────────────────────────────────────────────────────────────

def profit_and_loss(year: int, month: int) -> dict:
    conn = get_connection()
    start, end = _period_range(year, month)

    revenue = _get_totals_by_account(conn, start, end, "revenue")
    expenses = _get_totals_by_account(conn, start, end, "expense")

    total_revenue = sum(abs(r["total"]) for r in revenue)
    total_expenses = sum(abs(r["total"]) for r in expenses)
    net_income = total_revenue - total_expenses

    conn.close()
    return {
        "period": f"{year}-{month:02d}",
        "start": start,
        "end": end,
        "revenue": revenue,
        "total_revenue": total_revenue,
        "expenses": expenses,
        "total_expenses": total_expenses,
        "net_income": net_income,
    }


def profit_and_loss_comparison(year: int, month: int, compare: str = "mom") -> dict:
    """P&L with period comparison. compare: 'mom', 'yoy', 'qoq'."""
    current = profit_and_loss(year, month)

    if compare == "mom":
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        previous = profit_and_loss(prev_year, prev_month)
        label = f"{prev_year}-{prev_month:02d}"
    elif compare == "yoy":
        previous = profit_and_loss(year - 1, month)
        label = f"{year - 1}-{month:02d}"
    elif compare == "qoq":
        current_q = (month - 1) // 3 + 1
        prev_q = current_q - 1 if current_q > 1 else 4
        prev_q_year = year if current_q > 1 else year - 1
        # Use middle month of previous quarter for comparison
        prev_mid_month = (prev_q - 1) * 3 + 2
        previous = profit_and_loss(prev_q_year, prev_mid_month)
        label = f"Q{prev_q} {prev_q_year}"
    else:
        raise ValueError(f"Invalid compare type: {compare}")

    def calc_change(current_val, prev_val):
        if prev_val == 0:
            return {"amount": current_val, "pct": None}
        change = current_val - prev_val
        pct = (change / abs(prev_val)) * 100
        return {"amount": change, "pct": round(pct, 1)}

    return {
        "current": current,
        "previous": previous,
        "previous_label": label,
        "compare_type": compare,
        "revenue_change": calc_change(current["total_revenue"], previous["total_revenue"]),
        "expense_change": calc_change(current["total_expenses"], previous["total_expenses"]),
        "net_income_change": calc_change(current["net_income"], previous["net_income"]),
    }


# ─── Daily P&L ──────────────────────────────────────────────────────────────

def daily_pnl(date_str: str | None = None) -> dict:
    """Daily P&L snapshot. Defaults to today."""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()

    revenue = conn.execute(
        """SELECT a.name, SUM(t.amount) as total
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date = ? AND a.type = 'revenue' AND t.is_transfer = 0
           GROUP BY a.id""",
        (date_str,),
    ).fetchall()

    expenses = conn.execute(
        """SELECT a.name, SUM(t.amount) as total
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date = ? AND a.type = 'expense' AND t.is_transfer = 0
           GROUP BY a.id""",
        (date_str,),
    ).fetchall()

    total_rev = sum(abs(r["total"]) for r in revenue)
    total_exp = sum(abs(r["total"]) for r in expenses)

    # MTD figures
    month_start = date_str[:8] + "01"
    mtd_rev = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'revenue' AND t.is_transfer = 0""",
        (month_start, date_str),
    ).fetchone()[0]

    mtd_exp = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'expense' AND t.is_transfer = 0""",
        (month_start, date_str),
    ).fetchone()[0]

    # Occupancy for the day
    occ = conn.execute(
        "SELECT * FROM occupancy WHERE date = ?", (date_str,)
    ).fetchone()

    conn.close()

    result = {
        "date": date_str,
        "daily_revenue": total_rev,
        "daily_expenses": total_exp,
        "daily_net": total_rev - total_exp,
        "revenue_detail": [dict(r) for r in revenue],
        "expense_detail": [dict(r) for r in expenses],
        "mtd_revenue": mtd_rev,
        "mtd_expenses": mtd_exp,
        "mtd_net": mtd_rev - mtd_exp,
    }

    if occ:
        result["occupancy"] = {
            "rooms_available": occ["rooms_available"],
            "rooms_sold": occ["rooms_sold"],
            "occupancy_rate": round(occ["rooms_sold"] / occ["rooms_available"] * 100, 1) if occ["rooms_available"] > 0 else 0,
            "adr": occ["adr"],
            "revpar": occ["revpar"],
            "room_revenue": occ["room_revenue"],
        }

    return result


# ─── Balance Sheet ───────────────────────────────────────────────────────────

def balance_sheet(as_of: str | None = None) -> dict:
    """Balance sheet as of a given date (defaults to today)."""
    if as_of is None:
        as_of = datetime.now().strftime("%Y-%m-%d")

    conn = get_connection()

    def totals_for_type(acct_type):
        rows = conn.execute(
            """SELECT a.name, a.sub_type, SUM(t.amount) as total
               FROM transactions t
               JOIN accounts a ON t.account_id = a.id
               WHERE t.date <= ? AND a.type = ? AND t.is_transfer = 0
               GROUP BY a.id
               ORDER BY a.sub_type, a.name""",
            (as_of, acct_type),
        ).fetchall()
        return [dict(r) for r in rows]

    assets = totals_for_type("asset")
    liabilities = totals_for_type("liability")
    equity = totals_for_type("equity")

    # Calculate retained earnings from revenue - expenses
    net_income_row = conn.execute(
        """SELECT
            COALESCE(SUM(CASE WHEN a.type = 'revenue' THEN ABS(t.amount) ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN a.type = 'expense' THEN ABS(t.amount) ELSE 0 END), 0) as net
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date <= ? AND t.is_transfer = 0""",
        (as_of,),
    ).fetchone()

    retained_earnings = net_income_row["net"] if net_income_row else 0

    total_assets = sum(r["total"] for r in assets)
    total_liabilities = sum(abs(r["total"]) for r in liabilities)
    total_equity = sum(r["total"] for r in equity) + retained_earnings

    conn.close()

    return {
        "as_of": as_of,
        "assets": assets,
        "total_assets": total_assets,
        "liabilities": liabilities,
        "total_liabilities": total_liabilities,
        "equity": equity,
        "retained_earnings": retained_earnings,
        "total_equity": total_equity,
        "total_liabilities_and_equity": total_liabilities + total_equity,
    }


# ─── Cash Flow ───────────────────────────────────────────────────────────────

def cash_flow(year: int, month: int) -> dict:
    """Simple cash flow statement for a month."""
    conn = get_connection()
    start, end = _period_range(year, month)

    # Operating: revenue and expense transactions
    operating = conn.execute(
        """SELECT a.type, SUM(t.amount) as total
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ?
             AND a.type IN ('revenue', 'expense')
             AND t.is_transfer = 0
           GROUP BY a.type""",
        (start, end),
    ).fetchall()

    op_dict = {r["type"]: r["total"] for r in operating}
    cash_from_operations = abs(op_dict.get("revenue", 0)) - abs(op_dict.get("expense", 0))

    # All bank transactions (net cash movement)
    total_inflows = conn.execute(
        """SELECT COALESCE(SUM(amount), 0)
           FROM transactions
           WHERE date BETWEEN ? AND ? AND amount > 0 AND is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    total_outflows = conn.execute(
        """SELECT COALESCE(SUM(amount), 0)
           FROM transactions
           WHERE date BETWEEN ? AND ? AND amount < 0 AND is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    conn.close()

    return {
        "period": f"{year}-{month:02d}",
        "cash_from_operations": cash_from_operations,
        "total_inflows": total_inflows,
        "total_outflows": total_outflows,
        "net_cash_change": total_inflows + total_outflows,
    }


# ─── Occupancy & RevPAR ─────────────────────────────────────────────────────

def occupancy_metrics(year: int, month: int) -> dict:
    conn = get_connection()
    start, end = _period_range(year, month)

    rows = conn.execute(
        "SELECT * FROM occupancy WHERE date BETWEEN ? AND ? ORDER BY date",
        (start, end),
    ).fetchall()

    if not rows:
        conn.close()
        return {"period": f"{year}-{month:02d}", "data": [], "summary": None}

    total_available = sum(r["rooms_available"] for r in rows)
    total_sold = sum(r["rooms_sold"] for r in rows)
    total_revenue = sum(r["room_revenue"] for r in rows)

    conn.close()

    return {
        "period": f"{year}-{month:02d}",
        "days": len(rows),
        "daily_data": [dict(r) for r in rows],
        "summary": {
            "total_rooms_available": total_available,
            "total_rooms_sold": total_sold,
            "total_room_revenue": total_revenue,
            "occupancy_rate": round(total_sold / total_available * 100, 1) if total_available > 0 else 0,
            "adr": round(total_revenue / total_sold, 2) if total_sold > 0 else 0,
            "revpar": round(total_revenue / total_available, 2) if total_available > 0 else 0,
        },
    }
