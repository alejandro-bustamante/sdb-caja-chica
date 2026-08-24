"""Headless smoke tests for the app shell and views (plan Task 1, Task 8)."""

from __future__ import annotations

import flet as ft

from app.main import LEDGER_FILE_NAME, resolve_db_path
from app.ui import strings_es
from app.ui.components.balance_banner import BalanceBanner, build_balance_banner
from app.ui.components.user_bar import build_user_bar


def test_user_bar_and_balance_banner_build(monkeypatch):
    # Flet controls can be constructed without a live running app/window.
    bar = build_user_bar("Ana")
    banner = build_balance_banner(total_cents=1500, cash_cents=1000, qr_cents=500)
    assert isinstance(bar, ft.Control)
    assert isinstance(banner, ft.Control)


def _walk_controls(control):
    """Yield a built control tree depth-first (test helper)."""
    yield control
    for attr in ("content", "icon"):
        child = getattr(control, attr, None)
        if isinstance(child, ft.Control):
            yield from _walk_controls(child)
    controls = getattr(getattr(control, "content", None), "controls", None)
    if controls:
        for child in controls:
            yield from _walk_controls(child)


def _button_with_label(root, label: str) -> ft.TextButton:
    return next(
        c
        for c in _walk_controls(root)
        if isinstance(c, ft.TextButton) and c.content == label
    )


def test_user_bar_logout_button_invokes_callback():
    from app.ui import strings_es

    calls = []
    bar = build_user_bar("Ana", on_logout=lambda: calls.append(1))
    logout_button = _button_with_label(bar, strings_es.LOGOUT_BUTTON)
    logout_button.on_click(None)
    assert calls == [1]


def test_user_bar_without_logout_has_no_button():
    bar = build_user_bar("Ana")
    assert not any(isinstance(c, ft.TextButton) for c in bar.content.controls)


def test_onboarding_records_amount_and_continues(conn, user_id):
    from app.db.repositories import opening_cash as opening_cash_repo
    from app.ui.session import Session
    from app.ui.views.onboarding import build as build_onboarding

    class StubPage:
        def update(self):
            pass

    session = Session(user_id=user_id, user_name="Alice")
    done = []
    view = build_onboarding(
        conn, session, on_done=lambda: done.append(1), page=StubPage()
    )
    card = view.content.controls[4]  # the raised card holding field + button
    amount_field = card.content.controls[0]
    confirm_button = card.content.controls[1]

    amount_field.value = "123.45"
    confirm_button.on_click(None)

    row = opening_cash_repo.get_opening_cash(conn)
    assert row is not None and int(row["amount"]) == 12_345
    assert done == [1]


def test_onboarding_invalid_amount_shows_error_and_writes_nothing(conn, user_id):
    from app.db.repositories import opening_cash as opening_cash_repo
    from app.ui import strings_es
    from app.ui.session import Session
    from app.ui.views.onboarding import build as build_onboarding

    class StubPage:
        def update(self):
            pass

    session = Session(user_id=user_id, user_name="Alice")
    view = build_onboarding(conn, session, on_done=lambda: None, page=StubPage())
    status_text = view.content.controls[-1]
    card = view.content.controls[4]
    amount_field = card.content.controls[0]
    confirm_button = card.content.controls[1]

    amount_field.value = "abc"
    confirm_button.on_click(None)

    assert opening_cash_repo.get_opening_cash(conn) is None
    assert status_text.value == strings_es.ONBOARDING_INVALID_AMOUNT


def test_onboarding_skip_records_zero(conn, user_id):
    from app.db.repositories import opening_cash as opening_cash_repo
    from app.ui import strings_es
    from app.ui.session import Session
    from app.ui.views.onboarding import build as build_onboarding

    class StubPage:
        def update(self):
            pass

    session = Session(user_id=user_id, user_name="Alice")
    done = []
    view = build_onboarding(
        conn, session, on_done=lambda: done.append(1), page=StubPage()
    )
    skip_button = _button_with_label(view, strings_es.ONBOARDING_SKIP_BUTTON)
    skip_button.on_click(None)

    row = opening_cash_repo.get_opening_cash(conn)
    assert row is not None and int(row["amount"]) == 0
    assert done == [1]


def test_reactive_balance_banner_refreshes_from_conn(conn, user_id):
    banner = BalanceBanner()
    assert isinstance(banner.control, ft.Control)
    banner.refresh(conn)
    assert banner.control.content
    total_text = banner.control.content.controls[1]
    assert "$ 0.00" in total_text.value


def test_views_build_with_stub_page(conn, user_id, monkeypatch):
    class StubPage:
        def update(self):
            pass

        def show_dialog(self, dialog):
            pass

        def pop_dialog(self, dialog=None):
            pass

        overlay = []

    from app.ui.session import Session
    from app.ui.shell import build_shell
    from app.ui.views import (
        audit,
        cash_counts,
        catalog,
        debts,
        expenses,
        export,
        restock,
        sales,
    )
    from app.ui.views.user_picker import build_user_picker

    session = Session(user_id=user_id, user_name="Alice")
    page = StubPage()
    selected = []

    picker = build_user_picker(page, conn, selected.append)
    assert isinstance(picker, ft.Control)

    calls = []

    def on_change():
        calls.append(1)

    controls = {
        "sales": sales.build(conn, session, on_change, page=page),
        "catalog": catalog.build(conn, session, on_change, page=page),
        "restock": restock.build(conn, session, on_change, page=page),
        "expenses": expenses.build(conn, session, on_change, page=page),
        "debts": debts.build(conn, session, on_change, page=page),
        "cash_counts": cash_counts.build(conn, session, on_change, page=page),
        "export": export.build(conn, session, on_change, page=page),
        "audit": audit.build(conn, session, on_change, page=page),
    }
    for name, control in controls.items():
        assert isinstance(control, ft.Control), name
        assert calls == []

    shell = build_shell(page, conn, session)
    assert isinstance(shell, ft.Control)


def test_resolve_db_path_uses_env_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("SDB_CAJA_CHICA_DATA_DIR", str(tmp_path))
    assert resolve_db_path() == tmp_path / LEDGER_FILE_NAME
    assert (tmp_path / LEDGER_FILE_NAME).parent.exists()


def test_resolve_db_path_defaults_to_dev_data(monkeypatch, tmp_path):
    monkeypatch.delenv("SDB_CAJA_CHICA_DATA_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    path = resolve_db_path()
    assert "dev-data" in path.parts


def test_required_strings_exist():
    required = [
        "APP_TITLE",
        "USER_PICKER_TITLE",
        "USER_PICKER_PROMPT",
        "USER_PICKER_CREATE_LABEL",
        "BALANCE_LABEL",
        "CURRENT_USER_LABEL",
        "NAV_VENTAS",
        "NAV_CATALOGO",
        "NAV_RESTOCK",
        "NAV_GASTOS",
        "NAV_FIADO",
        "NAV_ARQUEO",
        "NAV_AUDITORIA",
        "SALES_TITLE",
        "CATALOG_TITLE",
        "RESTOCK_TITLE",
        "EXPENSES_TITLE",
        "DEBTS_TITLE",
        "ARQUEO_TITLE",
    ]
    for key in required:
        assert getattr(strings_es, key) is not None


def test_migrate_works_on_resolved_dev_path(monkeypatch, tmp_path):
    from app.db.connection import iter_tables, migrate, open_connection

    monkeypatch.delenv("SDB_CAJA_CHICA_DATA_DIR", raising=False)
    monkeypatch.chdir(tmp_path)
    db_path = resolve_db_path()
    migrate(db_path)
    with open_connection(db_path) as conn:
        assert "sales" in iter_tables(conn)
