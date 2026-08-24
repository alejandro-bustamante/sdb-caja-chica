"""Tests for the one-time opening cash entry (onboarding) repository."""

from __future__ import annotations

import pytest

from app.db.repositories import opening_cash as opening_cash_repo
from app.db.repositories.expenses import create_expense
from app.domain.balance import (
    compute_available_cash,
    compute_available_qr,
    compute_total_available,
)
from app.domain.types import ExpensePaymentInput


def test_fresh_ledger_needs_onboarding(conn):
    assert opening_cash_repo.needs_onboarding(conn) is True


def test_used_ledger_does_not_need_onboarding(conn, user_id):
    create_expense(
        conn,
        description="Luz",
        payments=[ExpensePaymentInput(method="cash", amount=1000)],
        user_id=user_id,
    )
    assert opening_cash_repo.needs_onboarding(conn) is False


def test_recorded_opening_cash_disables_onboarding(conn, user_id):
    opening_cash_repo.record_opening_cash(conn, 50_000, user_id)
    assert opening_cash_repo.needs_onboarding(conn) is False


def test_zero_amount_is_recorded_and_still_disables_onboarding(conn, user_id):
    """Skipping onboarding writes the row too: strictly a one-time offer."""
    opening_cash_repo.record_opening_cash(conn, 0, user_id)
    row = opening_cash_repo.get_opening_cash(conn)
    assert row is not None
    assert int(row["amount"]) == 0
    assert opening_cash_repo.needs_onboarding(conn) is False


def test_opening_cash_counts_into_available_cash(conn, user_id):
    opening_cash_repo.record_opening_cash(conn, 25_000, user_id)
    assert compute_available_cash(conn) == 25_000
    assert compute_available_qr(conn) == 0
    assert compute_total_available(conn) == 25_000


def test_opening_cash_respects_as_of_cutoff(conn, user_id):
    from app.db.connection import now

    opening_cash_repo.record_opening_cash(conn, 25_000, user_id)
    before_ts = int(now()) - 3600
    assert compute_available_cash(conn, as_of=before_ts) == 0


def test_only_one_row_per_ledger_by_convention(conn, user_id):
    """The repository exposes no update/delete; sums stay well-defined even if
    more than one insert ever happened (append-only ledger, AGENTS.md §1)."""
    other = user_id
    opening_cash_repo.record_opening_cash(conn, 10_000, other)
    rows = conn.execute("SELECT COUNT(*) AS c FROM opening_cash").fetchone()["c"]
    assert rows == 1


def test_opening_cash_records_acting_user(conn, user_id, other_user_id):
    opening_cash_repo.record_opening_cash(conn, 5_000, other_user_id)
    row = opening_cash_repo.get_opening_cash(conn)
    assert row is not None
    assert int(row["user_id"]) == other_user_id


@pytest.mark.parametrize("amount", [12_345])
def test_expected_cash_includes_opening_cash(conn, user_id, amount):
    from app.db.repositories.cash_counts import record_cash_count
    from app.db.repositories.users import create_user

    opening_cash_repo.record_opening_cash(conn, amount, user_id)
    counter = create_user(conn, "Bob")
    record_cash_count(conn, amount, counter)
    row = conn.execute(
        "SELECT expected_cash FROM cash_counts ORDER BY id DESC LIMIT 1"
    ).fetchone()
    assert int(row["expected_cash"]) == amount
