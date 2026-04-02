"""Budget management and variance analysis for Moraine Motel."""

from .database import get_connection
from .reports import _period_range


def set_budget(account_name: str, year: int, month: int, amount: float):
    """Set a budget amount for an account in a specific month."""
    conn = get_connection()
    account = conn.execute("SELECT id FROM accounts WHERE name = ?", (account_name,)).fetchone()
    if not account:
        conn.close()
        raise ValueError(f"Account not found: {account_name}")
    conn.execute(
        """INSERT INTO budgets (account_id, year, month, amount)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(account_id, year, month) DO UPDATE SET amount = excluded.amount""",
        (account["id"], year, month, amount),
    )
    conn.commit()
    conn.close()


def set_annual_budget(account_name: str, year: int, annual_amount: float, distribution: str = "even"):
    """Set budget for all 12 months. distribution: 'even' splits equally."""
    monthly = round(annual_amount / 12, 2)
    for m in range(1, 13):
        set_budget(account_name, year, m, monthly)


def budget_vs_actual(year: int, month: int) -> dict:
    """Budget vs actual report with variance analysis."""
    conn = get_connection()
    start, end = _period_range(year, month)

    rows = conn.execute(
        """SELECT a.name, a.type, a.sub_type, b.amount as budget,
                  COALESCE(SUM(ABS(t.amount)), 0) as actual
           FROM budgets b
           JOIN accounts a ON b.account_id = a.id
           LEFT JOIN transactions t ON t.account_id = a.id
                AND t.date BETWEEN ? AND ?
                AND t.is_transfer = 0
           WHERE b.year = ? AND b.month = ?
           GROUP BY a.id, b.amount
           ORDER BY a.type, a.sub_type, a.name""",
        (start, end, year, month),
    ).fetchall()

    items = []
    total_budget_rev = 0
    total_actual_rev = 0
    total_budget_exp = 0
    total_actual_exp = 0

    for r in rows:
        budget = r["budget"]
        actual = r["actual"]
        variance = actual - budget
        variance_pct = round((variance / budget) * 100, 1) if budget != 0 else None

        # For expenses, under budget is favorable; for revenue, over budget is favorable
        if r["type"] == "expense":
            favorable = variance <= 0
            total_budget_exp += budget
            total_actual_exp += actual
        else:
            favorable = variance >= 0
            total_budget_rev += budget
            total_actual_rev += actual

        items.append({
            "account": r["name"],
            "type": r["type"],
            "sub_type": r["sub_type"],
            "budget": budget,
            "actual": actual,
            "variance": variance,
            "variance_pct": variance_pct,
            "favorable": favorable,
        })

    conn.close()

    return {
        "period": f"{year}-{month:02d}",
        "items": items,
        "summary": {
            "total_budget_revenue": total_budget_rev,
            "total_actual_revenue": total_actual_rev,
            "revenue_variance": total_actual_rev - total_budget_rev,
            "total_budget_expenses": total_budget_exp,
            "total_actual_expenses": total_actual_exp,
            "expense_variance": total_actual_exp - total_budget_exp,
            "budget_net_income": total_budget_rev - total_budget_exp,
            "actual_net_income": total_actual_rev - total_actual_exp,
        },
    }


def ytd_budget_vs_actual(year: int, through_month: int) -> dict:
    """Year-to-date budget vs actual."""
    conn = get_connection()
    start = f"{year}-01-01"
    _, end = _period_range(year, through_month)

    rows = conn.execute(
        """SELECT a.name, a.type, a.sub_type,
                  COALESCE(SUM(b.amount), 0) as budget,
                  COALESCE((
                      SELECT SUM(ABS(t.amount))
                      FROM transactions t
                      WHERE t.account_id = a.id
                        AND t.date BETWEEN ? AND ?
                        AND t.is_transfer = 0
                  ), 0) as actual
           FROM budgets b
           JOIN accounts a ON b.account_id = a.id
           WHERE b.year = ? AND b.month BETWEEN 1 AND ?
           GROUP BY a.id
           ORDER BY a.type, a.sub_type, a.name""",
        (start, end, year, through_month),
    ).fetchall()

    items = []
    for r in rows:
        budget = r["budget"]
        actual = r["actual"]
        variance = actual - budget
        variance_pct = round((variance / budget) * 100, 1) if budget != 0 else None
        favorable = variance <= 0 if r["type"] == "expense" else variance >= 0

        items.append({
            "account": r["name"],
            "type": r["type"],
            "sub_type": r["sub_type"],
            "budget": budget,
            "actual": actual,
            "variance": variance,
            "variance_pct": variance_pct,
            "favorable": favorable,
        })

    conn.close()

    return {
        "period": f"{year} YTD through month {through_month}",
        "items": items,
    }
