"""Persistent current-user indicator bar (AGENTS.md §7: never remove/shrink).

The bar also hosts the logout action, placed at its right end: visible at all
times in the same space as the identity indicator, but styled as a quiet
text button so it never competes with the balance banner.
"""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from app.ui import strings_es
from app.ui.theme import ACCENT, ON_SURFACE, TEXT_MUTED, USER_BAR_BG


def build_user_bar(
    current_user_name: str, on_logout: Callable[[], None] | None = None
) -> ft.Control:
    children: list[ft.Control] = [
        ft.Icon(ft.Icons.PERSON, color=ACCENT),
        ft.Text(
            strings_es.CURRENT_USER_LABEL,
            color=TEXT_MUTED,
            size=13,
        ),
        ft.Text(
            current_user_name,
            color=ON_SURFACE,
            weight=ft.FontWeight.BOLD,
            size=16,
        ),
    ]
    if on_logout is not None:
        children.append(
            ft.Container(expand=True)  # pushes the action to the bar's right end
        )
        children.append(
            ft.TextButton(
                strings_es.LOGOUT_BUTTON,
                icon=ft.Icons.LOGOUT,
                on_click=lambda e: on_logout(),
                tooltip=strings_es.LOGOUT_TOOLTIP,
                style=ft.ButtonStyle(
                    color=TEXT_MUTED,
                    padding=ft.Padding.symmetric(horizontal=8),
                ),
            )
        )
    return ft.Container(
        content=ft.Row(children, spacing=8),
        bgcolor=USER_BAR_BG,
        padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        width=float("inf"),
    )
