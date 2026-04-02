"""Tax categorization and quarterly estimate calculations for Moraine Motel."""

from .database import get_connection
from .reports import _quarter_range, _year_range


# Federal quarterly estimate due dates
QUARTERLY_DUE_DATES = {
    1: "04-15",  # Q1: Jan-Mar, due April 15
    2: "06-15",  # Q2: Apr-May, due June 15
    3: "09-15",  # Q3: Jun-Aug, due September 15
    4: "01-15",  # Q4: Sep-Dec, due January 15 (next year)
}


def tax_summary_by_category(year: int) -> dict:
    """Group all transactions by Schedule C tax category for the year."""
    conn = get_connection()
    start, end = _year_range(year)

    rows = conn.execute(
        """SELECT a.tax_category, a.type, a.name,
                  SUM(ABS(t.amount)) as total
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ?
             AND a.tax_category IS NOT NULL
             AND t.is_transfer = 0
           GROUP BY a.tax_category, a.name
           ORDER BY a.tax_category, a.name""",
        (start, end),
    ).fetchall()

    categories = {}
    for r in rows:
        cat = r["tax_category"]
        if cat not in categories:
            categories[cat] = {"items": [], "total": 0}
        categories[cat]["items"].append({"account": r["name"], "amount": r["total"]})
        categories[cat]["total"] += r["total"]

    # Separate revenue and deductions
    gross_receipts = 0
    total_deductions = 0
    for cat, data in categories.items():
        if "Gross Receipts" in cat:
            gross_receipts += data["total"]
        else:
            total_deductions += data["total"]

    conn.close()

    return {
        "year": year,
        "categories": categories,
        "gross_receipts": gross_receipts,
        "total_deductions": total_deductions,
        "net_profit": gross_receipts - total_deductions,
    }


def quarterly_tax_estimate(year: int, quarter: int, tax_rate: float = 0.30) -> dict:
    """Calculate estimated quarterly tax payment.

    Args:
        tax_rate: Combined federal + state + SE tax rate (default 30%).
    """
    conn = get_connection()
    start, end = _quarter_range(year, quarter)

    revenue = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'revenue' AND t.is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    expenses = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t
           JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'expense' AND t.is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    conn.close()

    net_income = revenue - expenses
    estimated_tax = max(0, net_income * tax_rate)

    # Self-employment tax component (15.3% on 92.35% of net)
    se_base = net_income * 0.9235
    se_tax = se_base * 0.153 if se_base > 0 else 0

    due_date_suffix = QUARTERLY_DUE_DATES[quarter]
    due_year = year + 1 if quarter == 4 else year
    due_date = f"{due_year}-{due_date_suffix}"

    return {
        "year": year,
        "quarter": quarter,
        "period": f"Q{quarter} {year}",
        "revenue": revenue,
        "expenses": expenses,
        "net_income": net_income,
        "tax_rate": tax_rate,
        "estimated_tax": round(estimated_tax, 2),
        "self_employment_tax": round(se_tax, 2),
        "total_estimated_payment": round(estimated_tax + se_tax, 2),
        "due_date": due_date,
    }


def annual_tax_projection(year: int, through_month: int, tax_rate: float = 0.30) -> dict:
    """Project full-year taxes based on YTD performance."""
    conn = get_connection()
    start = f"{year}-01-01"
    from .reports import _period_range
    _, end = _period_range(year, through_month)

    ytd_rev = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'revenue' AND t.is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    ytd_exp = conn.execute(
        """SELECT COALESCE(SUM(ABS(t.amount)), 0)
           FROM transactions t JOIN accounts a ON t.account_id = a.id
           WHERE t.date BETWEEN ? AND ? AND a.type = 'expense' AND t.is_transfer = 0""",
        (start, end),
    ).fetchone()[0]

    conn.close()

    ytd_net = ytd_rev - ytd_exp
    months_elapsed = through_month
    projected_annual_net = (ytd_net / months_elapsed) * 12 if months_elapsed > 0 else 0
    projected_tax = max(0, projected_annual_net * tax_rate)

    se_base = projected_annual_net * 0.9235
    projected_se = se_base * 0.153 if se_base > 0 else 0

    return {
        "year": year,
        "through_month": through_month,
        "ytd_revenue": ytd_rev,
        "ytd_expenses": ytd_exp,
        "ytd_net_income": ytd_net,
        "projected_annual_net": round(projected_annual_net, 2),
        "projected_income_tax": round(projected_tax, 2),
        "projected_se_tax": round(projected_se, 2),
        "projected_total_tax": round(projected_tax + projected_se, 2),
        "recommended_quarterly": round((projected_tax + projected_se) / 4, 2),
    }
