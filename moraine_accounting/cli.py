"""CLI entry point for Moraine Motel Accounting Agent."""

import argparse
import sys
from datetime import datetime

from .database import init_db, get_connection, seed_chart_of_accounts
from .csv_import import import_csv, add_bank_account, list_bank_accounts
from .categorizer import auto_categorize_all, add_rule
from .reports import (
    profit_and_loss,
    profit_and_loss_comparison,
    daily_pnl,
    balance_sheet,
    cash_flow,
    occupancy_metrics,
)
from .budgets import set_budget, set_annual_budget, budget_vs_actual, ytd_budget_vs_actual
from .tax import tax_summary_by_category, quarterly_tax_estimate, annual_tax_projection
from .formatter import (
    format_pnl,
    format_pnl_comparison,
    format_daily_pnl,
    format_balance_sheet,
    format_cash_flow,
    format_occupancy,
    format_budget_vs_actual,
    format_tax_summary,
    format_quarterly_estimate,
    format_annual_projection,
)


def cmd_init(args):
    """Initialize the database and seed chart of accounts."""
    init_db()
    conn = get_connection()
    seed_chart_of_accounts(conn)
    conn.close()
    print("✓ Database initialized with motel chart of accounts.")


def cmd_add_account(args):
    """Add a bank/credit card account."""
    account_id = add_bank_account(args.name, args.type, args.institution or "", args.last4 or "")
    print(f"✓ Bank account added (ID: {account_id}): {args.name} ({args.type})")


def cmd_list_accounts(args):
    """List configured bank accounts."""
    accounts = list_bank_accounts()
    if not accounts:
        print("No bank accounts configured. Use: moraine add-account --name 'My Checking' --type checking")
        return
    print(f"\n  {'ID':>4}  {'Name':<30} {'Type':<15} {'Institution':<20} {'Last 4'}")
    print(f"  {'':─<80}")
    for a in accounts:
        print(f"  {a['id']:>4}  {a['name']:<30} {a['account_type']:<15} {a.get('institution', ''):<20} {a.get('last_4', '')}")
    print()


def cmd_import(args):
    """Import a CSV bank statement."""
    result = import_csv(args.file, args.bank_id, invert_sign=args.invert, format_name=args.format)
    print(f"✓ Imported {result['imported']} transactions, skipped {result['skipped_duplicates']} duplicates.")
    if result["errors"]:
        print(f"  Errors ({len(result['errors'])}):")
        for e in result["errors"][:10]:
            print(f"    - {e}")


def cmd_categorize(args):
    """Auto-categorize uncategorized transactions."""
    result = auto_categorize_all(dry_run=args.dry_run)
    prefix = "[DRY RUN] " if args.dry_run else "✓ "
    print(f"{prefix}Categorized {result['matched']}/{result['total']} transactions.")
    if result["unmatched"]:
        print(f"\n  Unmatched transactions ({len(result['unmatched'])}):")
        for tx in result["unmatched"][:20]:
            print(f"    ID {tx['id']:>6}: ${abs(tx['amount']):>10,.2f}  {tx['description'][:50]}")
        if len(result["unmatched"]) > 20:
            print(f"    ... and {len(result['unmatched']) - 20} more")


def cmd_add_rule(args):
    """Add a custom categorization rule."""
    add_rule(args.pattern, args.account, priority=args.priority)
    print(f"✓ Rule added: '{args.pattern}' → {args.account}")


def cmd_pnl(args):
    """Print P&L report."""
    if args.compare:
        data = profit_and_loss_comparison(args.year, args.month, args.compare)
        print(format_pnl_comparison(data))
    else:
        data = profit_and_loss(args.year, args.month)
        print(format_pnl(data))


def cmd_daily(args):
    """Print daily P&L."""
    data = daily_pnl(args.date)
    print(format_daily_pnl(data))


def cmd_balance_sheet(args):
    """Print balance sheet."""
    data = balance_sheet(args.date)
    print(format_balance_sheet(data))


def cmd_cash_flow(args):
    """Print cash flow statement."""
    data = cash_flow(args.year, args.month)
    print(format_cash_flow(data))


def cmd_occupancy(args):
    """Print occupancy metrics."""
    data = occupancy_metrics(args.year, args.month)
    print(format_occupancy(data))


def cmd_budget_set(args):
    """Set a monthly budget."""
    if args.annual:
        set_annual_budget(args.account, args.year, args.amount)
        print(f"✓ Annual budget set: {args.account} = ${args.amount:,.2f}/year (${args.amount / 12:,.2f}/mo)")
    else:
        set_budget(args.account, args.year, args.month, args.amount)
        print(f"✓ Budget set: {args.account} {args.year}-{args.month:02d} = ${args.amount:,.2f}")


def cmd_budget_report(args):
    """Print budget vs actual."""
    if args.ytd:
        data = ytd_budget_vs_actual(args.year, args.month)
    else:
        data = budget_vs_actual(args.year, args.month)
    print(format_budget_vs_actual(data))


def cmd_tax_summary(args):
    """Print tax summary by Schedule C category."""
    data = tax_summary_by_category(args.year)
    print(format_tax_summary(data))


def cmd_tax_estimate(args):
    """Print quarterly tax estimate."""
    data = quarterly_tax_estimate(args.year, args.quarter, tax_rate=args.rate)
    print(format_quarterly_estimate(data))


def cmd_tax_projection(args):
    """Print annual tax projection."""
    data = annual_tax_projection(args.year, args.month, tax_rate=args.rate)
    print(format_annual_projection(data))


def cmd_uncategorized(args):
    """List uncategorized transactions."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT t.id, t.date, t.description, t.amount, ba.name as bank
           FROM transactions t
           LEFT JOIN bank_accounts ba ON t.bank_account_id = ba.id
           WHERE t.account_id IS NULL AND t.is_transfer = 0
           ORDER BY t.date DESC
           LIMIT ?""",
        (args.limit,),
    ).fetchall()
    conn.close()

    if not rows:
        print("✓ All transactions are categorized!")
        return

    print(f"\n  Uncategorized Transactions ({len(rows)}):")
    print(f"  {'ID':>6}  {'Date':<12} {'Amount':>12}  {'Bank':<15} {'Description'}")
    print(f"  {'':─<80}")
    for r in rows:
        print(f"  {r['id']:>6}  {r['date']:<12} ${abs(r['amount']):>10,.2f}  {r['bank'] or ''::<15} {r['description'][:40]}")
    print()


def cmd_assign(args):
    """Manually assign a category to a transaction."""
    conn = get_connection()
    account = conn.execute("SELECT id, tax_category FROM accounts WHERE name = ?", (args.account,)).fetchone()
    if not account:
        print(f"Error: Account '{args.account}' not found.")
        conn.close()
        return
    conn.execute(
        "UPDATE transactions SET account_id = ?, tax_category = ? WHERE id = ?",
        (account["id"], account["tax_category"], args.tx_id),
    )
    conn.commit()
    conn.close()
    print(f"✓ Transaction {args.tx_id} assigned to '{args.account}'")


def cmd_accounts(args):
    """List chart of accounts."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT name, type, sub_type, tax_category FROM accounts WHERE is_active = 1 ORDER BY type, sub_type, name"
    ).fetchall()
    conn.close()

    current_type = None
    for r in rows:
        if r["type"] != current_type:
            current_type = r["type"]
            print(f"\n  [{current_type.upper()}]")
        tax = f"  ({r['tax_category']})" if r["tax_category"] else ""
        print(f"    {r['name']:<35} {r['sub_type'] or '':<15}{tax}")
    print()


def build_parser() -> argparse.ArgumentParser:
    now = datetime.now()

    parser = argparse.ArgumentParser(
        prog="moraine",
        description="Moraine Motel Accounting Agent",
    )
    sub = parser.add_subparsers(dest="command", help="Available commands")

    # init
    sub.add_parser("init", help="Initialize database and chart of accounts")

    # add-account
    p = sub.add_parser("add-account", help="Add a bank/credit card account")
    p.add_argument("--name", required=True, help="Account name")
    p.add_argument("--type", required=True, choices=["checking", "savings", "credit_card"])
    p.add_argument("--institution", help="Bank name")
    p.add_argument("--last4", help="Last 4 digits")

    # list-accounts
    sub.add_parser("list-accounts", help="List bank accounts")

    # import
    p = sub.add_parser("import", help="Import CSV bank statement")
    p.add_argument("file", help="Path to CSV file")
    p.add_argument("--bank-id", type=int, required=True, help="Bank account ID")
    p.add_argument("--invert", action="store_true", help="Invert transaction signs (for credit cards)")
    p.add_argument("--format", help="CSV format: chase, bofa, wells, generic_debit_credit")

    # categorize
    p = sub.add_parser("categorize", help="Auto-categorize transactions")
    p.add_argument("--dry-run", action="store_true", help="Preview without saving")

    # add-rule
    p = sub.add_parser("add-rule", help="Add categorization rule")
    p.add_argument("--pattern", required=True, help="Regex pattern to match")
    p.add_argument("--account", required=True, help="Account name to assign")
    p.add_argument("--priority", type=int, default=10, help="Rule priority (higher = first)")

    # uncategorized
    p = sub.add_parser("uncategorized", help="List uncategorized transactions")
    p.add_argument("--limit", type=int, default=50, help="Max rows to show")

    # assign
    p = sub.add_parser("assign", help="Manually assign category to a transaction")
    p.add_argument("tx_id", type=int, help="Transaction ID")
    p.add_argument("--account", required=True, help="Account name")

    # accounts
    sub.add_parser("accounts", help="List chart of accounts")

    # pnl
    p = sub.add_parser("pnl", help="Profit & Loss report")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month)
    p.add_argument("--compare", choices=["mom", "yoy", "qoq"], help="Comparison type")

    # daily
    p = sub.add_parser("daily", help="Daily P&L snapshot")
    p.add_argument("--date", default=None, help="Date (YYYY-MM-DD), defaults to today")

    # balance-sheet
    p = sub.add_parser("balance-sheet", help="Balance Sheet")
    p.add_argument("--date", default=None, help="As-of date (YYYY-MM-DD)")

    # cash-flow
    p = sub.add_parser("cash-flow", help="Cash Flow Statement")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month)

    # occupancy
    p = sub.add_parser("occupancy", help="Occupancy & RevPAR metrics")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month)

    # budget-set
    p = sub.add_parser("budget-set", help="Set a budget amount")
    p.add_argument("--account", required=True, help="Account name")
    p.add_argument("--amount", type=float, required=True, help="Budget amount")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month)
    p.add_argument("--annual", action="store_true", help="Spread evenly across 12 months")

    # budget-report
    p = sub.add_parser("budget-report", help="Budget vs Actual report")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month)
    p.add_argument("--ytd", action="store_true", help="Year-to-date comparison")

    # tax-summary
    p = sub.add_parser("tax-summary", help="Tax summary by Schedule C category")
    p.add_argument("--year", type=int, default=now.year)

    # tax-estimate
    p = sub.add_parser("tax-estimate", help="Quarterly tax estimate")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--quarter", type=int, required=True, choices=[1, 2, 3, 4])
    p.add_argument("--rate", type=float, default=0.30, help="Combined tax rate (default 0.30)")

    # tax-projection
    p = sub.add_parser("tax-projection", help="Annual tax projection")
    p.add_argument("--year", type=int, default=now.year)
    p.add_argument("--month", type=int, default=now.month, help="Project based on data through this month")
    p.add_argument("--rate", type=float, default=0.30, help="Combined tax rate (default 0.30)")

    return parser


COMMAND_MAP = {
    "init": cmd_init,
    "add-account": cmd_add_account,
    "list-accounts": cmd_list_accounts,
    "import": cmd_import,
    "categorize": cmd_categorize,
    "add-rule": cmd_add_rule,
    "uncategorized": cmd_uncategorized,
    "assign": cmd_assign,
    "accounts": cmd_accounts,
    "pnl": cmd_pnl,
    "daily": cmd_daily,
    "balance-sheet": cmd_balance_sheet,
    "cash-flow": cmd_cash_flow,
    "occupancy": cmd_occupancy,
    "budget-set": cmd_budget_set,
    "budget-report": cmd_budget_report,
    "tax-summary": cmd_tax_summary,
    "tax-estimate": cmd_tax_estimate,
    "tax-projection": cmd_tax_projection,
}


def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    handler = COMMAND_MAP.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
