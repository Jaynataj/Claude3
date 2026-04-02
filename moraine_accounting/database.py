"""SQLite database layer for Moraine Motel accounting."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "moraine.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        type TEXT NOT NULL CHECK(type IN ('asset','liability','equity','revenue','expense')),
        sub_type TEXT,
        tax_category TEXT,
        is_active INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS bank_accounts (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        account_type TEXT NOT NULL CHECK(account_type IN ('checking','savings','credit_card')),
        institution TEXT,
        last_4 TEXT,
        is_active INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY,
        date TEXT NOT NULL,
        description TEXT NOT NULL,
        amount REAL NOT NULL,
        bank_account_id INTEGER REFERENCES bank_accounts(id),
        account_id INTEGER REFERENCES accounts(id),
        category TEXT,
        tax_category TEXT,
        memo TEXT,
        is_transfer INTEGER DEFAULT 0,
        import_hash TEXT UNIQUE,
        created_at TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS budgets (
        id INTEGER PRIMARY KEY,
        account_id INTEGER REFERENCES accounts(id),
        year INTEGER NOT NULL,
        month INTEGER NOT NULL,
        amount REAL NOT NULL,
        UNIQUE(account_id, year, month)
    );

    CREATE TABLE IF NOT EXISTS rooms (
        id INTEGER PRIMARY KEY,
        room_number TEXT NOT NULL UNIQUE,
        room_type TEXT NOT NULL,
        rack_rate REAL NOT NULL,
        is_active INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS occupancy (
        id INTEGER PRIMARY KEY,
        date TEXT NOT NULL,
        rooms_available INTEGER NOT NULL,
        rooms_sold INTEGER NOT NULL,
        room_revenue REAL NOT NULL,
        adr REAL GENERATED ALWAYS AS (
            CASE WHEN rooms_sold > 0 THEN room_revenue / rooms_sold ELSE 0 END
        ) STORED,
        revpar REAL GENERATED ALWAYS AS (
            CASE WHEN rooms_available > 0 THEN room_revenue / rooms_available ELSE 0 END
        ) STORED,
        UNIQUE(date)
    );

    CREATE TABLE IF NOT EXISTS category_rules (
        id INTEGER PRIMARY KEY,
        pattern TEXT NOT NULL,
        account_id INTEGER REFERENCES accounts(id),
        category TEXT,
        tax_category TEXT,
        priority INTEGER DEFAULT 0
    );

    CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
    CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account_id);
    CREATE INDEX IF NOT EXISTS idx_transactions_bank ON transactions(bank_account_id);
    CREATE INDEX IF NOT EXISTS idx_occupancy_date ON occupancy(date);
    """)

    conn.commit()
    conn.close()


def seed_chart_of_accounts(conn: sqlite3.Connection):
    """Seed default motel chart of accounts."""
    accounts = [
        # Revenue
        ("Room Revenue", "revenue", "operating", "Schedule C - Gross Receipts"),
        ("Late Fees / Penalties", "revenue", "operating", "Schedule C - Gross Receipts"),
        ("Laundry Revenue", "revenue", "ancillary", "Schedule C - Gross Receipts"),
        ("Vending Revenue", "revenue", "ancillary", "Schedule C - Gross Receipts"),
        ("Other Revenue", "revenue", "ancillary", "Schedule C - Gross Receipts"),
        # Expenses - Payroll
        ("Wages & Salaries", "expense", "payroll", "Schedule C - Wages"),
        ("Payroll Taxes", "expense", "payroll", "Schedule C - Taxes & Licenses"),
        ("Employee Benefits", "expense", "payroll", "Schedule C - Employee Benefits"),
        # Expenses - Operations
        ("Cleaning Supplies", "expense", "operations", "Schedule C - Supplies"),
        ("Guest Supplies & Amenities", "expense", "operations", "Schedule C - Supplies"),
        ("Linens & Towels", "expense", "operations", "Schedule C - Supplies"),
        ("Laundry Expense", "expense", "operations", "Schedule C - Other Expenses"),
        ("Maintenance & Repairs", "expense", "operations", "Schedule C - Repairs & Maintenance"),
        ("Landscaping", "expense", "operations", "Schedule C - Other Expenses"),
        ("Pest Control", "expense", "operations", "Schedule C - Other Expenses"),
        # Expenses - Utilities
        ("Electric", "expense", "utilities", "Schedule C - Utilities"),
        ("Gas / Heating", "expense", "utilities", "Schedule C - Utilities"),
        ("Water & Sewer", "expense", "utilities", "Schedule C - Utilities"),
        ("Trash / Waste", "expense", "utilities", "Schedule C - Utilities"),
        ("Internet / Cable / Phone", "expense", "utilities", "Schedule C - Utilities"),
        # Expenses - Admin & Overhead
        ("Insurance", "expense", "overhead", "Schedule C - Insurance"),
        ("Property Tax", "expense", "overhead", "Schedule C - Taxes & Licenses"),
        ("Mortgage Interest", "expense", "overhead", "Schedule C - Mortgage Interest"),
        ("Rent / Lease", "expense", "overhead", "Schedule C - Rent"),
        ("Depreciation", "expense", "overhead", "Schedule C - Depreciation"),
        ("Accounting & Legal", "expense", "overhead", "Schedule C - Legal & Professional"),
        ("Office Supplies", "expense", "overhead", "Schedule C - Office Expenses"),
        ("Software & Subscriptions", "expense", "overhead", "Schedule C - Other Expenses"),
        # Expenses - Marketing
        ("Advertising", "expense", "marketing", "Schedule C - Advertising"),
        ("OTA Commissions", "expense", "marketing", "Schedule C - Commissions"),
        ("Website & Booking Fees", "expense", "marketing", "Schedule C - Other Expenses"),
        # Expenses - Other
        ("Bank Fees & CC Processing", "expense", "other", "Schedule C - Other Expenses"),
        ("Travel & Auto", "expense", "other", "Schedule C - Car & Truck Expenses"),
        ("Miscellaneous Expense", "expense", "other", "Schedule C - Other Expenses"),
        # Assets
        ("Checking Account", "asset", "current", None),
        ("Savings Account", "asset", "current", None),
        ("Property & Equipment", "asset", "fixed", None),
        ("Accumulated Depreciation", "asset", "contra", None),
        # Liabilities
        ("Credit Card", "liability", "current", None),
        ("Mortgage Payable", "liability", "long_term", None),
        ("Accounts Payable", "liability", "current", None),
        # Equity
        ("Owner's Equity", "equity", "equity", None),
        ("Retained Earnings", "equity", "equity", None),
    ]

    for name, atype, sub_type, tax_cat in accounts:
        conn.execute(
            "INSERT OR IGNORE INTO accounts (name, type, sub_type, tax_category) VALUES (?, ?, ?, ?)",
            (name, atype, sub_type, tax_cat),
        )
    conn.commit()
