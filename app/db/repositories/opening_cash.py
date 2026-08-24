"""Repository for the one-time opening cash entry (onboarding).

A brand-new ledger may start with money already in the drawer. That amount is
recorded here exactly once (amount 0 records the explicit "started empty"
choice so onboarding never asks twice) and every balance computation adds it
as part of the derived ledger sums — there is no cached "current balance"
anywhere (AGENTS.md §1). The table has no UPDATE/DELETE code paths: a
write-once insert per ledger is the whole contract.
"""

from __future__ import annotations

import sqlite3

from app.db.connection import now, rowid, transaction

# Tables whose presence of rows means the ledger is already in real use (so
# onboarding must not be offered even if no opening-cash row exists — e.g. an
# old database upgraded before this table was introduced).
_USAGE_TABLES = ("sales", "expenses", "batches", "cash_counts")


def record_opening_cash(
    conn: sqlite3.Connection, amount: int, user_id: int, note: str | None = None
) -> int:
    """Insert the one-time opening cash row; returns its physical id."""
    with transaction(conn):
        cur = conn.execute(
            "INSERT INTO opening_cash (amount, timestamp, user_id, note)"
            " VALUES (?, ?, ?, ?)",
            (amount, now(), user_id, note),
        )
        return rowid(cur)


def get_opening_cash(conn: sqlite3.Connection) -> sqlite3.Row | None:
    """The opening-cash row for this ledger, or ``None`` if not recorded yet."""
    return conn.execute(
        "SELECT id, amount, timestamp, user_id, note FROM opening_cash"
        " ORDER BY id LIMIT 1"
    ).fetchone()


def get_opening_cash_at(conn: sqlite3.Connection, as_of: int) -> int:
    """Opening cash as of a unix timestamp (0 when recorded later / absent)."""
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM opening_cash"
        " WHERE timestamp <= ?",
        (as_of,),
    ).fetchone()
    return int(row["total"])


def needs_onboarding(conn: sqlite3.Connection) -> bool:
    """Whether this ledger should still offer the one-time initial-cash step.

    True only for an untouched ledger: nothing recorded in any business
    table AND no opening-cash row yet. A used ledger upgraded from an older
    app version must never be treated as fresh.
    """
    if get_opening_cash(conn) is not None:
        return False
    for table in _USAGE_TABLES:
        count = conn.execute(f"SELECT COUNT(*) AS c FROM {table}").fetchone()["c"]
        if count:
            return False
    return True
