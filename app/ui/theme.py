"""Central UI theme: a single dark palette plus semantic color tokens.

Every screen must pull colors from here instead of hardcoding Material
palette constants (``ft.Colors.GREY_300``, ``RED_700``, ...) — that is what
made the app look inconsistent. The scheme is a deep neutral charcoal/black
surface stack with a muted red accent (company colors); warning stays amber
and positive confirmations use a light neutral tone so that success and
error messages remain distinguishable even though both families lean warm.

Accessibility notes: accent red (#E57373) and error red (#FF6E63) both clear
4.5:1 against the charcoal surfaces; button text is near-black on the accent
(≈5.6:1); balance-banner text is near-black on an off-white banner (≈15:1).

UI-facing strings stay in ``strings_es.py`` (Spanish); everything here is
code-level naming in English (see guidelines/code_style.md).
"""

from __future__ import annotations

import flet as ft

# --- Core palette -----------------------------------------------------------
# Deep neutral charcoal surfaces, lightest at the "highest" elevation, with a
# single muted red accent used for selection, primary actions and highlights.
_PRIMARY = "#E57373"
_ON_PRIMARY = "#2B0F0D"
_PRIMARY_CONTAINER = "#3A1518"
_ON_PRIMARY_CONTAINER = "#F2B8B5"

_SURFACES = "#141416"
_ON_SURFACE = "#E4E4E7"
_ON_SURFACE_VARIANT = "#9C9CA4"

_SUCCESS = "#E3E3E3"  # light neutral: positive confirmations (greens retired)
_DANGER = "#FF6E63"
_WARNING = "#DDB36A"

# Tinted dark containers for banners / badges / inline callouts.
_DANGER_CONTAINER = "#3A1411"
_WARNING_CONTAINER = "#33290F"
_NEUTRAL_CONTAINER = "#242428"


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
            surface=_SURFACES,
            on_surface=_ON_SURFACE,
            surface_container_lowest="#0D0D0F",
            surface_container_low="#161618",
            surface_container="#1B1B1E",
            surface_container_high="#222225",
            surface_container_highest="#2A2A2E",
            on_surface_variant=_ON_SURFACE_VARIANT,
            outline="#3A3A3F",
            outline_variant="#28282C",
            error=_DANGER,
            on_error="#2B0F0C",
        ),
    )


# --- Semantic tokens (use these everywhere) ---------------------------------

CARD_BORDER = "#28282C"  # hairline borders around list rows / boxed lists
DETAIL_BG = "#202023"  # inset background for expanded detail blocks

TEXT_MUTED = _ON_SURFACE_VARIANT  # hints, empty-state messages, captions
TEXT_SECONDARY = "#BEBEC4"  # de-emphasized body text (notes, metadata)
ON_SURFACE = _ON_SURFACE  # default text color on surfaces
ON_SURFACE_VARIANT = _ON_SURFACE_VARIANT  # alias of TEXT_MUTED for rail/icons

SUCCESS = _SUCCESS  # success status messages
DANGER = _DANGER  # error status messages
WARNING = _WARNING  # cautionary hints and edit-mode markers

ACCENT = _PRIMARY  # selection highlight, accent icons
ON_ACCENT = _ON_PRIMARY  # text/icons on top of ACCENT or PRIMARY_CONTAINER

ACCENT_CONTAINER = _PRIMARY_CONTAINER  # tinted badge/banner background
ON_ACCENT_CONTAINER = _ON_PRIMARY_CONTAINER
ON_ACCENT_CONTAINER_DIM = "#C98A86"  # de-emphasized text on tinted banners

NEUTRAL_BADGE_BG = _NEUTRAL_CONTAINER  # "INACTIVO" style badges
NEUTRAL_BADGE_FG = TEXT_SECONDARY

EDIT_BANNER_BG = _WARNING_CONTAINER  # sales edit-mode banner
EDIT_BANNER_FG = _WARNING

USER_BAR_BG = "#18181B"  # header user bar — quiet, distinct from content

# Balance banner — deliberately off-white so the most prominent number in the
# app sits on maximum contrast, independent of the red accent.
BALANCE_BANNER_BG = "#FAFAFA"  # the single most prominent element
BALANCE_BANNER_FG = "#1A1A1A"  # main figures on the banner
BALANCE_BANNER_FG_DIM = "#5C5C5C"  # labels/captions on the banner

ARCHIVE_BANNER_BG = _WARNING_CONTAINER  # read-only archive mode header
