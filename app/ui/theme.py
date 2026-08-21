"""Central UI theme: a single dark palette plus semantic color tokens.

Every screen must pull colors from here instead of hardcoding Material
palette constants (``ft.Colors.GREY_300``, ``RED_700``, ...) — that is what
made the app look inconsistent. The scheme is a deep slate/charcoal surface
stack with a muted teal accent; success/danger/warning are desaturated so
they sit comfortably on the dark surfaces.

UI-facing strings stay in ``strings_es.py`` (Spanish); everything here is
code-level naming in English per AGENTS.md §3.
"""

from __future__ import annotations

import flet as ft

# --- Core palette -----------------------------------------------------------
# Deep slate surfaces, lightest at the "highest" elevation, with a single
# muted teal accent used for selection, primary actions and the balance.
_PRIMARY = "#5FB8AE"
_ON_PRIMARY = "#07211E"
_PRIMARY_CONTAINER = "#14403B"
_ON_PRIMARY_CONTAINER = "#A8DED7"

_SURFACE = "#14181D"
_ON_SURFACE = "#E4E8EB"
_ON_SURFACE_VARIANT = "#98A2AB"

_SUCCESS = "#6FC28F"
_DANGER = "#E88A80"
_WARNING = "#DDB36A"

# Tinted dark containers for banners / badges / inline callouts.
_SUCCESS_CONTAINER = "#16352A"
_DANGER_CONTAINER = "#3B2320"
_WARNING_CONTAINER = "#33290F"
_NEUTRAL_CONTAINER = "#272F37"


def apply_theme(page: ft.Page) -> None:
    """Install the app-wide dark theme on the page. Call once at startup."""
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(
        color_scheme_seed=_PRIMARY,
        color_scheme=ft.ColorScheme(
            primary=_PRIMARY,
            on_primary=_ON_PRIMARY,
            primary_container=_PRIMARY_CONTAINER,
            on_primary_container=_ON_PRIMARY_CONTAINER,
            secondary=_PRIMARY,
            on_secondary=_ON_PRIMARY,
            surface=_SURFACE,
            on_surface=_ON_SURFACE,
            surface_container_lowest="#0F1216",
            surface_container_low="#171C22",
            surface_container="#1C2229",
            surface_container_high="#232A32",
            surface_container_highest="#2B333C",
            on_surface_variant=_ON_SURFACE_VARIANT,
            outline="#39434D",
            outline_variant="#262E36",
            error=_DANGER,
            on_error="#2B0F0C",
        ),
    )


# --- Semantic tokens (use these everywhere) ---------------------------------

CARD_BORDER = "#262E36"  # hairline borders around list rows / boxed lists
DETAIL_BG = "#20262D"  # inset background for expanded detail blocks

TEXT_MUTED = _ON_SURFACE_VARIANT  # hints, empty-state messages, captions
TEXT_SECONDARY = "#B9C2CA"  # de-emphasized body text (notes, metadata)
ON_SURFACE = _ON_SURFACE  # default text color on surfaces
ON_SURFACE_VARIANT = _ON_SURFACE_VARIANT  # alias of TEXT_MUTED for rail/icons

SUCCESS = _SUCCESS  # success status messages
DANGER = _DANGER  # error status messages
WARNING = _WARNING  # cautionary hints and edit-mode markers

ACCENT = _PRIMARY  # selection highlight, accent icons
ON_ACCENT = _ON_PRIMARY  # text/icons on top of ACCENT or PRIMARY_CONTAINER

ACCENT_CONTAINER = _PRIMARY_CONTAINER  # tinted badge/banner background
ON_ACCENT_CONTAINER = _ON_PRIMARY_CONTAINER
ON_ACCENT_CONTAINER_DIM = "#7FB5AD"  # de-emphasized text on tinted banners

NEUTRAL_BADGE_BG = _NEUTRAL_CONTAINER  # "INACTIVO" style badges
NEUTRAL_BADGE_FG = TEXT_SECONDARY

EDIT_BANNER_BG = _WARNING_CONTAINER  # sales edit-mode banner
EDIT_BANNER_FG = _WARNING

USER_BAR_BG = "#1B242E"  # header user bar — quiet, distinct from content
BALANCE_BANNER_BG = "#123B36"  # the single most prominent element
ARCHIVE_BANNER_BG = _WARNING_CONTAINER  # read-only archive mode header
