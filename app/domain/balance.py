"""Derived money/stock calculations — pure SELECTs, never any writes.

Money is stored as integer cents and every computation here uses integer
arithmetic (exact — no floats). The formulas follow DESIGN.md §3.8, with
expenses split by payment method:

    available_cash = opening_cash + cash_sales + collected_debt_payments - cash_expenses
    available_qr   = qr_sales - qr_expenses
    total_available = available_cash + available_qr

Each balance is derived from the underlying ledger tables at query time —
nothing here is ever cached or stored as a mutable value (AGENTS.md §1).
"""

from __future__ import annotations

import sqlite3

_CURRENT_SALE_IDS_SQL = """
SELECT s.id
FROM sales s
JOIN (
    SELECT logical_id, MAX(version) AS max_version
    FROM sales
    {as_of_cond}
    GROUP BY logical_id
) latest
  ON latest.logical_id = s.logical_id
 AND latest.max_version = s.version
WHERE s.deleted_at IS NULL
"""


def _current_sale_ids(conn: sqlite3.Connection, as_of: int | None) -> list[int]:
    if as_of is not None:
        sql = _CURRENT_SALE_IDS_SQL.format(as_of_cond="WHERE timestamp <= ?")
        params: tuple = (as_of,)
    else:
        sql = _CURRENT_SALE_IDS_SQL.format(as_of_cond="")
        params = ()
    return [row["id"] for row in conn.execute(sql, params)]


def _sum_sale_payments(
    conn: sqlite3.Connection, sale_ids: list[int], method: str
) -> int:
    if not sale_ids:
        return 0
    placeholders = ",".join("?" * len(sale_ids))
    row = conn.execute(
        f"SELECT COALESCE(SUM(amount), 0) AS total"
        f" FROM sale_payments"
        f" WHERE method = ? AND sale_id IN ({placeholders})",
        (method, *sale_ids),
    ).fetchone()
    return int(row["total"])


def _current_expense_ids(conn: sqlite3.Connection, as_of: int | None) -> list[int]:
    as_of_cond = "WHERE timestamp <= ?" if as_of is not None else ""
    params: tuple = () if as_of is None else (as_of,)
    sql = f"""
    SELECT e.id
    FROM expenses e
    JOIN (
        SELECT logical_id, MAX(version) AS max_version
        FROM expenses
        {as_of_cond}
        GROUP BY logical_id
    ) latest
      ON latest.logical_id = e.logical_id
     AND latest.max_version = e.version
    WHERE e.deleted_at IS NULL
    """
    return [row["id"] for row in conn.execute(sql, params)]


def _sum_expense_payments(
    conn: sqlite3.Connection, expense_ids: list[int], method: str
) -> int:
    if not expense_ids:
        return 0
    placeholders = ",".join("?" * len(expense_ids))
    row = conn.execute(
        f"SELECT COALESCE(SUM(amount), 0) AS total"
        f" FROM expense_payments"
        f" WHERE method = ? AND expense_id IN ({placeholders})",
        (method, *expense_ids),
    ).fetchone()
    return int(row["total"])


# No join back to "current sale version" is needed here: sales.py's
# _reject_edited_credit_sale_with_collections guarantees a credit sale can
# never be re-versioned (edited/voided) once it has debt_payments, so every
# debt_payments row is always attached to a sale's one and only version.
# If that guard is ever removed, this function must be revisited.
#
# TODO(reviewer): confirm debt payment method assumption. DESIGN.md §3.8 left
# the split ambiguous ("collected debt payments (cash portion...)"). This app
# treats every debt collection as cash (option (a) in plan-03 Task 1.4): the
# smallest change, no schema migration, and matches the likely real-world case
# (a fiado is usually settled in cash at the register). There is no `method`
# column on `debt_payments`; if a QR-settled debt is ever needed, that requires
# migration 0004 (option (b)).
def _sum_collected_debt_payments(
    conn: sqlite3.Connection, as_of: int | None
) -> int:
    sql = "SELECT COALESCE(SUM(amount), 0) AS total FROM debt_payments"
    params: tuple = ()
    if as_of is not None:
        sql += " WHERE timestamp <= ?"
        params = (as_of,)
    return int(conn.execute(sql, params).fetchone()["total"])


def _sum_opening_cash(conn: sqlite3.Connection, as_of: int | None) -> int:
    """One-time opening cash recorded at onboarding (0 when not yet recorded).

    Part of the derived cash sum like any other ledger entry — never a cached
    balance (AGENTS.md §1). ``as_of`` excludes an opening row recorded after
    the cutoff, matching the other range/as-of sums.
    """
    sql = "SELECT COALESCE(SUM(amount), 0) AS total FROM opening_cash"
    params: tuple = ()
    if as_of is not None:
        sql += " WHERE timestamp <= ?"
        params = (as_of,)
    return int(conn.execute(sql, params).fetchone()["total"])


def compute_available_cash(conn: sqlite3.Connection, as_of: int | None = None) -> int:
    """Cash available in the drawer, in integer cents.

    opening cash + cash_sales + collected debt payments - cash expenses.
    """
    sale_ids = _current_sale_ids(conn, as_of)
    cash_sales = _sum_sale_payments(conn, sale_ids, "cash")
    collected = _sum_collected_debt_payments(conn, as_of)
    expense_ids = _current_expense_ids(conn, as_of)
    expenses = _sum_expense_payments(conn, expense_ids, "cash")
    return _sum_opening_cash(conn, as_of) + cash_sales + collected - expenses


def compute_available_qr(conn: sqlite3.Connection, as_of: int | None = None) -> int:
    """QR-app money, in integer cents (qr sales, minus QR-paid expenses)."""
    sale_ids = _current_sale_ids(conn, as_of)
    qr_sales = _sum_sale_payments(conn, sale_ids, "qr")
    expense_ids = _current_expense_ids(conn, as_of)
    expenses = _sum_expense_payments(conn, expense_ids, "qr")
    return qr_sales - expenses


def compute_total_available(conn: sqlite3.Connection, as_of: int | None = None) -> int:
    """Total money available = available cash + available QR, in cents."""
    return compute_available_cash(conn, as_of) + compute_available_qr(conn, as_of)


def compute_expected_cash(conn: sqlite3.Connection) -> int:
    """What the drawer should contain right now — i.e. available cash.

    Used by ``record_cash_count`` to snapshot ``expected_cash``.
    """
    return compute_available_cash(conn)


def _current_sale_ids_in_range(
    conn: sqlite3.Connection, from_ts: int, to_ts: int
) -> list[int]:
    """Current, non-deleted sale version ids whose version row lies in the range."""
    sql = _CURRENT_SALE_IDS_SQL.format(
        as_of_cond="WHERE timestamp >= ? AND timestamp <= ?"
    )
    return [row["id"] for row in conn.execute(sql, (from_ts, to_ts))]


def _current_expense_ids_in_range(
    conn: sqlite3.Connection, from_ts: int, to_ts: int
) -> list[int]:
    """Current, non-deleted expense version ids whose version row lies in the range."""
    rows = conn.execute(
        """
        SELECT e.id
        FROM expenses e
        JOIN (
            SELECT logical_id, MAX(version) AS max_version
            FROM expenses
            WHERE timestamp >= ? AND timestamp <= ?
            GROUP BY logical_id
        ) latest
          ON latest.logical_id = e.logical_id
         AND latest.max_version = e.version
        WHERE e.deleted_at IS NULL
        """,
        (from_ts, to_ts),
    ).fetchall()
    return [row["id"] for row in rows]


def _sum_collected_debt_payments_in_range(
    conn: sqlite3.Connection, from_ts: int, to_ts: int
) -> int:
    """Collected debt payments within the range — every collection is cash
    (see the TODO(reviewer) note on ``_sum_collected_debt_payments``)."""
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM debt_payments"
        " WHERE timestamp >= ? AND timestamp <= ?",
        (from_ts, to_ts),
    ).fetchone()
    return int(row["total"])


def _sum_opening_cash_in_range(
    conn: sqlite3.Connection, from_ts: int, to_ts: int
) -> int:
    """Opening cash recorded within the range — same range discipline as the
    other Balance-sheet figures so the export stays internally consistent."""
    row = conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM opening_cash"
        " WHERE timestamp >= ? AND timestamp <= ?",
        (from_ts, to_ts),
    ).fetchone()
    return int(row["total"])


def compute_range_totals(
    conn: sqlite3.Connection, from_ts: int, to_ts: int
) -> dict[str, int]:
    """Range-scoped ledger totals for the Excel export's Balance sheet.

    Each figure filters to current, non-deleted versions whose version-row
    timestamp falls within ``[from_ts, to_ts]`` — the same current-version SQL
    pattern (and the same per-method payment sums) the ``compute_available_*``
    functions use, so the export can never disagree with the balance the app
    shows for that same range. Returns:

      ``cash_sales``, ``qr_sales``, ``debts_collected``, ``cash_expenses``,
      ``qr_expenses``, ``opening_cash`` (the one-time initial drawer entry
      when it was recorded inside the range), ``net`` (= opening cash +
      cash+qr+collected - expenses).
    """
    sale_ids = _current_sale_ids_in_range(conn, from_ts, to_ts)
    cash_sales = _sum_sale_payments(conn, sale_ids, "cash")
    qr_sales = _sum_sale_payments(conn, sale_ids, "qr")
    expense_ids = _current_expense_ids_in_range(conn, from_ts, to_ts)
    cash_expenses = _sum_expense_payments(conn, expense_ids, "cash")
    qr_expenses = _sum_expense_payments(conn, expense_ids, "qr")
    debts_collected = _sum_collected_debt_payments_in_range(conn, from_ts, to_ts)
    opening_cash = _sum_opening_cash_in_range(conn, from_ts, to_ts)
    net = (
        opening_cash
        + cash_sales
        + qr_sales
        + debts_collected
        - cash_expenses
        - qr_expenses
    )
    return {
        "cash_sales": cash_sales,
        "qr_sales": qr_sales,
        "debts_collected": debts_collected,
        "cash_expenses": cash_expenses,
        "qr_expenses": qr_expenses,
        "opening_cash": opening_cash,
        "net": net,
    }


def compute_current_stock(conn: sqlite3.Connection, product_id: int) -> int:
    """Current stock level of one product: SUM of its signed movements."""
    row = conn.execute(
        "SELECT COALESCE(SUM(quantity_delta), 0) AS stock"
        " FROM stock_movements"
        " WHERE product_id = ?",
        (product_id,),
    ).fetchone()
    return int(row["stock"])


def format_cents(cents: int) -> str:
    """Format integer cents as a currency string for display (monetary only).

    UI-facing wording lives in strings_es.py; this only shapes the number.
    """
    sign = "-" if cents < 0 else ""
    absolute = abs(cents)
    return f"{sign}{absolute // 100}.{absolute % 100:02d}"
