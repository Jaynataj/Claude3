"""CLI output formatting for Moraine Motel reports."""


def fmt_currency(amount: float | None) -> str:
    if amount is None:
        return "—"
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"


def fmt_pct(value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:+.1f}%"


def separator(width: int = 60) -> str:
    return "─" * width


def header(title: str, width: int = 60) -> str:
    lines = [
        "",
        "═" * width,
        f"  {title}",
        "═" * width,
    ]
    return "\n".join(lines)


def sub_header(title: str, width: int = 60) -> str:
    return f"\n  {title}\n  {'-' * (width - 4)}"


def format_pnl(data: dict) -> str:
    lines = [header(f"PROFIT & LOSS — {data['period']}")]
    lines.append(sub_header("REVENUE"))

    for item in data["revenue"]:
        name = item["name"]
        total = abs(item["total"])
        lines.append(f"    {name:<36} {fmt_currency(total):>16}")

    lines.append(f"  {'':─<56}")
    lines.append(f"    {'TOTAL REVENUE':<36} {fmt_currency(data['total_revenue']):>16}")

    lines.append(sub_header("EXPENSES"))

    current_sub = None
    for item in data["expenses"]:
        if item["sub_type"] != current_sub:
            current_sub = item["sub_type"]
            lines.append(f"\n    [{current_sub.upper() if current_sub else 'OTHER'}]")
        name = item["name"]
        total = abs(item["total"])
        lines.append(f"      {name:<34} {fmt_currency(total):>16}")

    lines.append(f"  {'':─<56}")
    lines.append(f"    {'TOTAL EXPENSES':<36} {fmt_currency(data['total_expenses']):>16}")
    lines.append(f"\n  {'':═<56}")
    lines.append(f"    {'NET INCOME':<36} {fmt_currency(data['net_income']):>16}")
    lines.append("")

    return "\n".join(lines)


def format_pnl_comparison(data: dict) -> str:
    current = data["current"]
    previous = data["previous"]
    ctype = data["compare_type"].upper()

    lines = [header(f"P&L COMPARISON ({ctype}) — {current['period']} vs {data['previous_label']}")]

    lines.append(f"\n    {'':40} {'Current':>12} {'Previous':>12} {'Change':>12}")
    lines.append(f"    {'':─<76}")

    lines.append(f"    {'Total Revenue':<40} {fmt_currency(current['total_revenue']):>12} "
                  f"{fmt_currency(previous['total_revenue']):>12} "
                  f"{fmt_pct(data['revenue_change']['pct']):>12}")

    lines.append(f"    {'Total Expenses':<40} {fmt_currency(current['total_expenses']):>12} "
                  f"{fmt_currency(previous['total_expenses']):>12} "
                  f"{fmt_pct(data['expense_change']['pct']):>12}")

    lines.append(f"    {'':─<76}")

    lines.append(f"    {'Net Income':<40} {fmt_currency(current['net_income']):>12} "
                  f"{fmt_currency(previous['net_income']):>12} "
                  f"{fmt_pct(data['net_income_change']['pct']):>12}")
    lines.append("")

    return "\n".join(lines)


def format_daily_pnl(data: dict) -> str:
    lines = [header(f"DAILY P&L — {data['date']}")]

    lines.append(sub_header("TODAY"))
    lines.append(f"    {'Revenue':<36} {fmt_currency(data['daily_revenue']):>16}")
    lines.append(f"    {'Expenses':<36} {fmt_currency(data['daily_expenses']):>16}")
    lines.append(f"    {'Net':<36} {fmt_currency(data['daily_net']):>16}")

    lines.append(sub_header("MONTH-TO-DATE"))
    lines.append(f"    {'Revenue':<36} {fmt_currency(data['mtd_revenue']):>16}")
    lines.append(f"    {'Expenses':<36} {fmt_currency(data['mtd_expenses']):>16}")
    lines.append(f"    {'Net':<36} {fmt_currency(data['mtd_net']):>16}")

    if "occupancy" in data:
        occ = data["occupancy"]
        lines.append(sub_header("OCCUPANCY"))
        lines.append(f"    {'Rooms Sold':<36} {occ['rooms_sold']:>16}")
        lines.append(f"    {'Rooms Available':<36} {occ['rooms_available']:>16}")
        lines.append(f"    {'Occupancy Rate':<36} {occ['occupancy_rate']:>15.1f}%")
        lines.append(f"    {'ADR':<36} {fmt_currency(occ['adr']):>16}")
        lines.append(f"    {'RevPAR':<36} {fmt_currency(occ['revpar']):>16}")
    lines.append("")

    return "\n".join(lines)


def format_balance_sheet(data: dict) -> str:
    lines = [header(f"BALANCE SHEET — As of {data['as_of']}")]

    lines.append(sub_header("ASSETS"))
    for item in data["assets"]:
        lines.append(f"    {item['name']:<36} {fmt_currency(item['total']):>16}")
    lines.append(f"  {'':─<56}")
    lines.append(f"    {'TOTAL ASSETS':<36} {fmt_currency(data['total_assets']):>16}")

    lines.append(sub_header("LIABILITIES"))
    for item in data["liabilities"]:
        lines.append(f"    {item['name']:<36} {fmt_currency(abs(item['total'])):>16}")
    lines.append(f"  {'':─<56}")
    lines.append(f"    {'TOTAL LIABILITIES':<36} {fmt_currency(data['total_liabilities']):>16}")

    lines.append(sub_header("EQUITY"))
    for item in data["equity"]:
        lines.append(f"    {item['name']:<36} {fmt_currency(item['total']):>16}")
    lines.append(f"    {'Retained Earnings':<36} {fmt_currency(data['retained_earnings']):>16}")
    lines.append(f"  {'':─<56}")
    lines.append(f"    {'TOTAL EQUITY':<36} {fmt_currency(data['total_equity']):>16}")

    lines.append(f"\n  {'':═<56}")
    lines.append(f"    {'TOTAL LIAB. + EQUITY':<36} {fmt_currency(data['total_liabilities_and_equity']):>16}")
    lines.append("")

    return "\n".join(lines)


def format_cash_flow(data: dict) -> str:
    lines = [header(f"CASH FLOW — {data['period']}")]
    lines.append(f"    {'Cash from Operations':<36} {fmt_currency(data['cash_from_operations']):>16}")
    lines.append(f"    {'Total Inflows':<36} {fmt_currency(data['total_inflows']):>16}")
    lines.append(f"    {'Total Outflows':<36} {fmt_currency(data['total_outflows']):>16}")
    lines.append(f"  {'':─<56}")
    lines.append(f"    {'Net Cash Change':<36} {fmt_currency(data['net_cash_change']):>16}")
    lines.append("")
    return "\n".join(lines)


def format_occupancy(data: dict) -> str:
    if not data.get("summary"):
        return f"No occupancy data for {data['period']}."

    s = data["summary"]
    lines = [header(f"OCCUPANCY METRICS — {data['period']}")]
    lines.append(f"    {'Days Tracked':<36} {data['days']:>16}")
    lines.append(f"    {'Total Rooms Available':<36} {s['total_rooms_available']:>16}")
    lines.append(f"    {'Total Rooms Sold':<36} {s['total_rooms_sold']:>16}")
    lines.append(f"    {'Occupancy Rate':<36} {s['occupancy_rate']:>15.1f}%")
    lines.append(f"    {'Total Room Revenue':<36} {fmt_currency(s['total_room_revenue']):>16}")
    lines.append(f"    {'ADR (Avg Daily Rate)':<36} {fmt_currency(s['adr']):>16}")
    lines.append(f"    {'RevPAR':<36} {fmt_currency(s['revpar']):>16}")
    lines.append("")
    return "\n".join(lines)


def format_budget_vs_actual(data: dict) -> str:
    lines = [header(f"BUDGET vs ACTUAL — {data['period']}")]
    lines.append(f"\n    {'Account':<30} {'Budget':>12} {'Actual':>12} {'Variance':>12} {'':>6}")
    lines.append(f"    {'':─<76}")

    current_type = None
    for item in data["items"]:
        if item["type"] != current_type:
            current_type = item["type"]
            lines.append(f"\n  [{current_type.upper()}]")
        flag = "✓" if item["favorable"] else "✗"
        lines.append(
            f"    {item['account']:<30} {fmt_currency(item['budget']):>12} "
            f"{fmt_currency(item['actual']):>12} {fmt_pct(item['variance_pct']):>12} {flag:>6}"
        )

    s = data["summary"]
    lines.append(f"\n  {'':═<76}")
    lines.append(f"    {'Revenue':<30} {fmt_currency(s['total_budget_revenue']):>12} "
                  f"{fmt_currency(s['total_actual_revenue']):>12}")
    lines.append(f"    {'Expenses':<30} {fmt_currency(s['total_budget_expenses']):>12} "
                  f"{fmt_currency(s['total_actual_expenses']):>12}")
    lines.append(f"    {'Net Income':<30} {fmt_currency(s['budget_net_income']):>12} "
                  f"{fmt_currency(s['actual_net_income']):>12}")
    lines.append("")

    return "\n".join(lines)


def format_tax_summary(data: dict) -> str:
    lines = [header(f"TAX SUMMARY (Schedule C) — {data['year']}")]

    for cat, info in data["categories"].items():
        lines.append(f"\n  {cat}")
        for item in info["items"]:
            lines.append(f"    {item['account']:<36} {fmt_currency(item['amount']):>16}")
        lines.append(f"    {'Subtotal':<36} {fmt_currency(info['total']):>16}")

    lines.append(f"\n  {'':═<56}")
    lines.append(f"    {'Gross Receipts':<36} {fmt_currency(data['gross_receipts']):>16}")
    lines.append(f"    {'Total Deductions':<36} {fmt_currency(data['total_deductions']):>16}")
    lines.append(f"    {'Net Profit (Schedule C)':<36} {fmt_currency(data['net_profit']):>16}")
    lines.append("")

    return "\n".join(lines)


def format_quarterly_estimate(data: dict) -> str:
    lines = [header(f"QUARTERLY TAX ESTIMATE — {data['period']}")]
    lines.append(f"    {'Revenue':<36} {fmt_currency(data['revenue']):>16}")
    lines.append(f"    {'Expenses':<36} {fmt_currency(data['expenses']):>16}")
    lines.append(f"    {'Net Income':<36} {fmt_currency(data['net_income']):>16}")
    lines.append(f"  {'':─<56}")
    lines.append(f"    {'Estimated Income Tax':<36} {fmt_currency(data['estimated_tax']):>16}")
    lines.append(f"    {'Self-Employment Tax':<36} {fmt_currency(data['self_employment_tax']):>16}")
    lines.append(f"    {'TOTAL ESTIMATED PAYMENT':<36} {fmt_currency(data['total_estimated_payment']):>16}")
    lines.append(f"    {'Due Date':<36} {data['due_date']:>16}")
    lines.append("")
    return "\n".join(lines)


def format_annual_projection(data: dict) -> str:
    lines = [header(f"ANNUAL TAX PROJECTION — {data['year']} (through month {data['through_month']})")]
    lines.append(sub_header("YEAR-TO-DATE"))
    lines.append(f"    {'Revenue':<36} {fmt_currency(data['ytd_revenue']):>16}")
    lines.append(f"    {'Expenses':<36} {fmt_currency(data['ytd_expenses']):>16}")
    lines.append(f"    {'Net Income':<36} {fmt_currency(data['ytd_net_income']):>16}")
    lines.append(sub_header("PROJECTED ANNUAL"))
    lines.append(f"    {'Projected Net Income':<36} {fmt_currency(data['projected_annual_net']):>16}")
    lines.append(f"    {'Projected Income Tax':<36} {fmt_currency(data['projected_income_tax']):>16}")
    lines.append(f"    {'Projected SE Tax':<36} {fmt_currency(data['projected_se_tax']):>16}")
    lines.append(f"    {'Total Projected Tax':<36} {fmt_currency(data['projected_total_tax']):>16}")
    lines.append(f"    {'Recommended Quarterly':<36} {fmt_currency(data['recommended_quarterly']):>16}")
    lines.append("")
    return "\n".join(lines)
