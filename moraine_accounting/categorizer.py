"""Auto-categorization engine for motel transactions."""

import re
from .database import get_connection

# Default rules mapping description patterns to account names
DEFAULT_RULES = [
    # Revenue patterns
    (r"(?i)(booking\.com|expedia|airbnb|hotels\.com|agoda|vrbo)", "OTA Commissions"),
    (r"(?i)(room\s*(rent|rev)|lodging|nightly|guest\s*pay|front\s*desk)", "Room Revenue"),
    (r"(?i)(late\s*fee|penalty|no.show|cancel)", "Late Fees / Penalties"),
    (r"(?i)(laundry\s*rev|coin\s*laundry|washer)", "Laundry Revenue"),
    (r"(?i)(vending|snack|soda)", "Vending Revenue"),
    # Payroll
    (r"(?i)(payroll|adp|gusto|paychex|quickbooks\s*payroll|wage|salary)", "Wages & Salaries"),
    (r"(?i)(fica|suta|futa|payroll\s*tax)", "Payroll Taxes"),
    (r"(?i)(health\s*ins|dental|vision|401k|benefit)", "Employee Benefits"),
    # Utilities
    (r"(?i)(electric|power|energy|eversource|duke\s*energy|pge|pacific\s*gas)", "Electric"),
    (r"(?i)(gas\s*(bill|company)|propane|heating\s*oil|natural\s*gas)", "Gas / Heating"),
    (r"(?i)(water|sewer|municipal\s*util)", "Water & Sewer"),
    (r"(?i)(trash|waste|garbage|disposal|recycl)", "Trash / Waste"),
    (r"(?i)(internet|cable|comcast|spectrum|att|verizon|phone|telecom)", "Internet / Cable / Phone"),
    # Operations
    (r"(?i)(cleaning|janitorial|mop|bleach|disinfect|clorox)", "Cleaning Supplies"),
    (r"(?i)(shampoo|soap|toilet\s*paper|tissue|amenit|guest\s*supply)", "Guest Supplies & Amenities"),
    (r"(?i)(linen|towel|sheet|bedding|pillow)", "Linens & Towels"),
    (r"(?i)(laundry\s*(exp|svc|service)|dry\s*clean)", "Laundry Expense"),
    (r"(?i)(repair|maintenance|maint|handyman|plumb|hvac|appliance|fix)", "Maintenance & Repairs"),
    (r"(?i)(landscap|lawn|mow|garden|tree|snow\s*remov)", "Landscaping"),
    (r"(?i)(pest|exterminator|terminix|orkin)", "Pest Control"),
    # Insurance & Tax
    (r"(?i)(insurance|ins\s*prem|liability\s*ins|property\s*ins)", "Insurance"),
    (r"(?i)(property\s*tax|real\s*estate\s*tax|county\s*tax)", "Property Tax"),
    (r"(?i)(mortgage|loan\s*pay|principal|interest\s*pay)", "Mortgage Interest"),
    # Admin
    (r"(?i)(accounting|bookkeep|cpa|legal|attorney|lawyer)", "Accounting & Legal"),
    (r"(?i)(office\s*supply|staple|paper|ink|printer|office\s*depot)", "Office Supplies"),
    (r"(?i)(software|subscript|saas|quickbook|freshbook|adobe)", "Software & Subscriptions"),
    # Marketing
    (r"(?i)(advertis|marketing|promo|google\s*ads|facebook\s*ads|yelp)", "Advertising"),
    (r"(?i)(commission|ota\s*fee|channel\s*fee|booking\s*fee)", "OTA Commissions"),
    (r"(?i)(website|domain|hosting|godaddy|squarespace|wix)", "Website & Booking Fees"),
    # Other
    (r"(?i)(bank\s*fee|service\s*charge|cc\s*fee|credit\s*card\s*fee|processing|stripe|square\s*fee)", "Bank Fees & CC Processing"),
    (r"(?i)(gas\s*station|fuel|mileage|uber|lyft|travel)", "Travel & Auto"),
    # Transfers (not expenses)
    (r"(?i)(transfer|xfer|moved?\s*funds)", None),
]


def categorize_transaction(description: str, amount: float) -> dict | None:
    """Match a transaction description to an account using rules."""
    conn = get_connection()

    # Check custom rules first (higher priority)
    custom_rules = conn.execute(
        """SELECT cr.pattern, a.name, cr.category, cr.tax_category
           FROM category_rules cr
           JOIN accounts a ON cr.account_id = a.id
           ORDER BY cr.priority DESC"""
    ).fetchall()

    for rule in custom_rules:
        if re.search(rule["pattern"], description, re.IGNORECASE):
            conn.close()
            return {
                "account_name": rule["name"],
                "category": rule["category"],
                "tax_category": rule["tax_category"],
            }

    conn.close()

    # Fall back to default rules
    for pattern, account_name in DEFAULT_RULES:
        if re.search(pattern, description):
            if account_name is None:
                return {"account_name": None, "category": "transfer", "tax_category": None}
            return {"account_name": account_name, "category": None, "tax_category": None}

    return None


def auto_categorize_all(dry_run: bool = False) -> dict:
    """Categorize all uncategorized transactions."""
    conn = get_connection()
    uncategorized = conn.execute(
        "SELECT id, description, amount FROM transactions WHERE account_id IS NULL"
    ).fetchall()

    matched = 0
    unmatched = []

    for tx in uncategorized:
        result = categorize_transaction(tx["description"], tx["amount"])
        if result and result["account_name"]:
            if not dry_run:
                account = conn.execute(
                    "SELECT id, tax_category FROM accounts WHERE name = ?",
                    (result["account_name"],),
                ).fetchone()
                if account:
                    conn.execute(
                        """UPDATE transactions
                           SET account_id = ?, category = ?, tax_category = ?
                           WHERE id = ?""",
                        (account["id"], result["category"], account["tax_category"], tx["id"]),
                    )
            matched += 1
        elif result and result["category"] == "transfer":
            if not dry_run:
                conn.execute(
                    "UPDATE transactions SET is_transfer = 1 WHERE id = ?",
                    (tx["id"],),
                )
            matched += 1
        else:
            unmatched.append({"id": tx["id"], "description": tx["description"], "amount": tx["amount"]})

    if not dry_run:
        conn.commit()
    conn.close()

    return {"matched": matched, "unmatched": unmatched, "total": len(uncategorized)}


def add_rule(pattern: str, account_name: str, priority: int = 10):
    """Add a custom categorization rule."""
    conn = get_connection()
    account = conn.execute("SELECT id FROM accounts WHERE name = ?", (account_name,)).fetchone()
    if not account:
        conn.close()
        raise ValueError(f"Account not found: {account_name}")
    conn.execute(
        "INSERT INTO category_rules (pattern, account_id, priority) VALUES (?, ?, ?)",
        (pattern, account["id"], priority),
    )
    conn.commit()
    conn.close()
