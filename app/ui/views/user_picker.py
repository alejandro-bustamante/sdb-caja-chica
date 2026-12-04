"""User picker view (mandatory at app start).

Login is the primary action of this screen: selecting an existing user gets
most of the visual weight — a large title, a big dropdown and a full-width
filled button inside a raised card. Creating a user is a secondary path
(first run / new employee): a single compact line below the card, collapsed
behind a small text link that expands an inline one-field form. It stays
always reachable, never hidden: this is the only identity mechanism, and there
is no real authentication.
"""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from app.db.repositories import users as users_repo
from app.ui import strings_es
from app.ui.theme import DANGER, TEXT_MUTED

_CARD_WIDTH = 460
_LOGIN_BUTTON_HEIGHT = 52


def build_user_picker(
    page: ft.Page,
    conn,
    on_user_selected: Callable[[int], None],
) -> ft.Control:
    all_users = users_repo.list_all_users(conn)

    message = ft.Text(strings_es.USER_PICKER_PROMPT, size=15, color=TEXT_MUTED)
    name_field = ft.TextField(
        label=strings_es.USER_PICKER_CREATE_HINT,
        width=260,
        dense=True,
    )
    create_form_row = ft.Row(
        [name_field],
        alignment=ft.MainAxisAlignment.CENTER,
        visible=False,
        spacing=8,
    )

    user_dropdown = ft.Dropdown(
        label=strings_es.USER_PICKER_DROPDOWN_LABEL,
        width=_CARD_WIDTH - 64,
        options=[ft.dropdown.Option(key=str(u.id), text=u.name) for u in all_users],
    )
    selected_id: list[int] = []

    def _show_error(target: ft.Text) -> None:
        target.value = strings_es.USER_REQUIRED_ERROR
        target.color = DANGER
        page.update()

    def on_user_clicked(_):
        if user_dropdown.value:
            selected_id.append(int(user_dropdown.value))
            on_user_selected(int(user_dropdown.value))
        else:
            _show_error(message)

    def create_user(_):
        name = name_field.value.strip() if name_field.value else ""
        if not name:
            _show_error(create_message)
            return
        new_id = users_repo.create_user(conn, name)
        on_user_selected(new_id)

    # Login is the primary path: one large filled button dominating the card.
    select_button = ft.Button(
        strings_es.USER_PICKER_SELECT_BUTTON,
        on_click=on_user_clicked,
        width=_CARD_WIDTH - 64,
        height=_LOGIN_BUTTON_HEIGHT,
    )
    create_confirm_button = ft.TextButton(
        strings_es.USER_PICKER_CREATE_BUTTON, on_click=create_user
    )

    login_children: list[ft.Control] = [
        message,
        user_dropdown,
        select_button,
    ]
    if not all_users:
        # First run: nothing to select yet — surface the hint and open the
        # (secondary) create form right away so it is the way in.
        select_button.disabled = True
        login_children.insert(
            0,
            ft.Text(
                strings_es.USER_PICKER_NO_USERS,
                color=TEXT_MUTED,
                size=12,
            ),
        )
        create_form_row.visible = True

    def _toggle_create_form(_):
        create_form_row.visible = not create_form_row.visible
        if create_form_row.visible:
            create_form_row.controls = [
                name_field,
                create_confirm_button,
            ]
        page.update()

    create_toggle = ft.TextButton(
        strings_es.USER_PICKER_CREATE_LABEL,
        icon=ft.Icons.PERSON_ADD_ALT,
        on_click=_toggle_create_form,
        style=ft.ButtonStyle(padding=ft.Padding.symmetric(horizontal=8)),
    )
    create_message = ft.Text("", size=12)

    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        padding=ft.Padding.symmetric(horizontal=80, vertical=0),
        content=ft.Column(
            [
                ft.Text(
                    strings_es.APP_TITLE, size=32, weight=ft.FontWeight.BOLD
                ),
                ft.Text(
                    strings_es.APP_SUBTITLE,
                    color=TEXT_MUTED,
                    size=14,
                ),
                ft.Container(height=24),
                # --- Primary: log in as an existing user -----------------
                ft.Container(
                    width=_CARD_WIDTH,
                    padding=32,
                    border_radius=16,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    border=ft.Border.all(width=1, color=ft.Colors.OUTLINE_VARIANT),
                    content=ft.Column(
                        [
                            ft.Text(
                                strings_es.USER_PICKER_TITLE,
                                size=20,
                                weight=ft.FontWeight.BOLD,
                            ),
                            *login_children,
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=14,
                    ),
                ),
                # --- Secondary: first-time user creation -----------------
                ft.Container(height=8),
                create_toggle,
                create_message,
                create_form_row,
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
    )
