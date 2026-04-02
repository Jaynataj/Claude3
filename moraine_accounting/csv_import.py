"""CSV import module for bank statements."""

import csv
import hashlib
from datetime import datetime
from pathlib import Path

from .database import get_connection


# Common CSV column mappings per bank format
COLUMN_MAPS = {
    "default": {"date": "Date", "description": "Description", "amount": "Amount"},
    "chase": {"date": "Posting Date", "description": "Description", "amount": "Amount"},
    "bofa": {"date": "Date", "description": "Description", "amount": "Amount"},
    "wells": {"date": "Date", "description": "Description", "amount": "Amount"},
    "generic_debit_credit": {
        "date": "Date",
        "description": "Description",
        "debit": "Debit",
        "credit": "Credit",
    },
}

DATE_FORMATS = ["%m/%d/%Y", "%Y-%m-%d", "%m-%d-%Y", "%m/%d/%y", "%Y/%m/%d"]


def parse_date(date_str: str) -> str:
    date_str = date_str.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date: {date_str}")


def make_hash(date: str, description: str, amount: float, bank_id: int) -> str:
    raw = f"{date}|{description}|{amount}|{bank_id}"
    return hashlib.sha256(raw.encode()).hexdigest()


def detect_format(headers: list[str]) -> dict:
    headers_lower = [h.lower().strip() for h in headers]

    if "posting date" in headers_lower:
        return COLUMN_MAPS["chase"]

    if "debit" in headers_lower and "credit" in headers_lower:
        return COLUMN_MAPS["generic_debit_credit"]

    return COLUMN_MAPS["default"]


def import_csv(
    file_path: str,
    bank_account_id: int,
    invert_sign: bool = False,
    format_name: str | None = None,
) -> dict:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    conn = get_connection()

    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        col_map = COLUMN_MAPS.get(format_name, detect_format(headers)) if format_name else detect_format(headers)

        imported = 0
        skipped = 0
        errors = []

        for i, row in enumerate(reader, start=2):
            try:
                date_str = row.get(col_map["date"], "").strip()
                description = row.get(col_map.get("description", "Description"), "").strip()

                if "debit" in col_map and "credit" in col_map:
                    debit = row.get(col_map["debit"], "").strip().replace(",", "").replace("$", "")
                    credit = row.get(col_map["credit"], "").strip().replace(",", "").replace("$", "")
                    if debit:
                        amount = -abs(float(debit))
                    elif credit:
                        amount = abs(float(credit))
                    else:
                        continue
                else:
                    amount_str = row.get(col_map["amount"], "").strip().replace(",", "").replace("$", "")
                    if not amount_str:
                        continue
                    amount = float(amount_str)

                if invert_sign:
                    amount = -amount

                date = parse_date(date_str)
                tx_hash = make_hash(date, description, amount, bank_account_id)

                conn.execute(
                    """INSERT INTO transactions (date, description, amount, bank_account_id, import_hash)
                       VALUES (?, ?, ?, ?, ?)""",
                    (date, description, amount, bank_account_id, tx_hash),
                )
                imported += 1

            except sqlite3.IntegrityError:
                skipped += 1
            except Exception as e:
                errors.append(f"Row {i}: {e}")

    conn.commit()
    conn.close()

    return {"imported": imported, "skipped_duplicates": skipped, "errors": errors}


import sqlite3


def list_bank_accounts() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM bank_accounts WHERE is_active = 1").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_bank_account(name: str, account_type: str, institution: str = "", last_4: str = "") -> int:
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO bank_accounts (name, account_type, institution, last_4) VALUES (?, ?, ?, ?)",
        (name, account_type, institution, last_4),
    )
    conn.commit()
    account_id = cur.lastrowid
    conn.close()
    return account_id
