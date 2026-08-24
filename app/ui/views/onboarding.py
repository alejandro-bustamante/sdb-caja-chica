"""First-run onboarding: one-time entry of the money already in the drawer.

Shown only when the shell is about to open an untouched ledger (no business
rows and no opening-cash row yet — see ``opening_cash.needs_onboarding``), so
a shop that already has cash on hand starts with a correct balance. The step
is deliberately unmissable: it takes over the whole screen with one large
money field and a single primary action.

Recording amount 0 via "Empezar con $ 0" writes the row too, making the offer
strictly one-time per ledger. The write goes through the repository (which
records the acting user, AGENTS.md §6) and never touches anything else.
"""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from app.db.repositories import opening_cash as opening_cash_repo
from app.ui import strings_es
from app.ui.session import Session
from app.ui.theme import ACCENT, DANGER, ON_SURFACE, TEXT_SECONDARY
from app.ui.views.common_controller import parse_money_input

_CARD_WIDTH = 460


def build(
    conn,
    session: Session,
    on_done: Callable[[], None],
    page: ft.Page | None = None,
) -> ft.Control:
    def _update() -> None:
        if page is not None:
            page.update()

    status_text = ft.Text("", color=DANGER)
    amount_field = ft.TextField(
        label=strings_es.ONBOARDING_AMOUNT_LABEL,
        keyboard_type=ft.KeyboardType.NUMBER,
        width=_CARD_WIDTH - 64,
        autofocus=True,
    )

    def _record(amount_cents: int) -> None:
        opening_cash_repo.record_opening_cash(conn, amount_cents, session.user_id)
        on_done()

    def _on_confirm(_e) -> None:
        parsed = (
            parse_money_input(amount_field.value)
            if (amount_field.value or "").strip()
            else None
        )
        if parsed is None:
            status_text.value = strings_es.ONBOARDING_INVALID_AMOUNT
            _update()
            return
        _record(parsed)

    def _on_skip(_e) -> None:
        _record(0)

    confirm_button = ft.Button(
        strings_es.ONBOARDING_CONFIRM_BUTTON,
        on_click=_on_confirm,
        width=_CARD_WIDTH - 64,
        height=52,
    )
    skip_button = ft.TextButton(strings_es.ONBOARDING_SKIP_BUTTON, on_click=_on_skip)

    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        padding=ft.Padding.symmetric(horizontal=80, vertical=0),
        content=ft.Column(
            [
                ft.Icon(ft.Icons.SAVINGS, size=48, color=ACCENT),
                ft.Text(
                    strings_es.ONBOARDING_TITLE,
                    size=28,
                    weight=ft.FontWeight.BOLD,
                    color=ON_SURFACE,
                ),
                ft.Container(
                    width=_CARD_WIDTH - 96,
                    content=ft.Text(
                        strings_es.ONBOARDING_SUBTITLE,
                        color=TEXT_SECONDARY,
                        size=14,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ),
                ft.Container(height=16),
                ft.Container(
                    width=_CARD_WIDTH,
                    padding=32,
                    border_radius=16,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.all(width=1, color=ft.Colors.OUTLINE_VARIANT),
                    content=ft.Column(
                        [amount_field, confirm_button],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=14,
                    ),
                ),
                ft.Container(height=8),
                skip_button,
                status_text,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
    )
