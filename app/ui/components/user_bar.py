"""Persistent current-user indicator bar (AGENTS.md §7: never remove/shrink)."""

from __future__ import annotations

import flet as ft

from app.ui import strings_es
from app.ui.theme import ACCENT, ON_SURFACE, TEXT_MUTED, USER_BAR_BG


def build_user_bar(current_user_name: str) -> ft.Control:
    return ft.Container(
        content=ft.Row(
            [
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
            ],
            spacing=8,
        ),
        bgcolor=USER_BAR_BG,
        padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        width=float("inf"),
    )
