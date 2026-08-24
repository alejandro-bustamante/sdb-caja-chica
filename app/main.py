"""Application entry point.

Resolves the SQLite ledger path, runs pending migrations, and launches the
Flet shell (mandatory user picker -> app shell with persistent user bar +
total available balance banner and navigation across the daily-use screens).
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import flet as ft

from app.db.connection import migrate, open_connection
from app.db.repositories import opening_cash as opening_cash_repo
from app.db.repositories import users as users_repo
from app.services.backup import DAILY_BACKUP_DIR_NAME, ensure_daily_backup
from app.ui import strings_es
from app.ui.session import Session
from app.ui.shell import build_shell
from app.ui.theme import apply_theme
from app.ui.views.onboarding import build as build_onboarding
from app.ui.views.user_picker import build_user_picker

logger = logging.getLogger(__name__)

APP_NAME = "SDB Caja Chica"
LEDGER_FILE_NAME = "ledger.db"

# Override for testing / dev / custom deployments. When unset, a packaged
# (frozen) executable stores the ledger in the per-user local app-data folder
# (hidden from casual browsing on Windows: %LOCALAPPDATA%\<APP_NAME>); when
# running from source it stays in ./dev-data/ so dev runs never touch real data.
_DATA_DIR_ENV = "SDB_CAJA_CHICA_DATA_DIR"


def _default_data_dir() -> Path:
    """Ledger folder for packaged executables when the env override is unset."""
    if getattr(sys, "frozen", False):
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / APP_NAME
        if sys.platform == "win32":
            return Path.home() / "AppData" / "Local" / APP_NAME
        xdg_data_home = os.environ.get("XDG_DATA_HOME")
        if xdg_data_home:
            return Path(xdg_data_home) / APP_NAME
        return Path.home() / ".local" / "share" / APP_NAME
    return Path(__file__).resolve().parent.parent / "dev-data"


def resolve_db_path() -> Path:
    """Return the ledger file path, creating its parent folder if needed."""
    env_dir = os.environ.get(_DATA_DIR_ENV)
    base = Path(env_dir) if env_dir else _default_data_dir()
    base.mkdir(parents=True, exist_ok=True)
    return base / LEDGER_FILE_NAME


def _run_daily_backup(db_path: Path) -> None:
    """Refresh the rolling daily backup; a failure must not block startup."""
    try:
        ensure_daily_backup(db_path, db_path.parent / DAILY_BACKUP_DIR_NAME)
    except Exception:
        logger.warning("Daily backup failed for %s", db_path, exc_info=True)


def main(page: ft.Page) -> None:
    page.title = strings_es.APP_TITLE
    apply_theme(page)

    db_path = resolve_db_path()
    migrate(db_path)
    conn = open_connection(db_path)
    _run_daily_backup(db_path)

    def on_user_selected(user_id: int) -> None:
        user = users_repo.get_user(conn, user_id)
        assert user is not None
        session = Session(user_id=user.id, user_name=user.name)
        page.clean()
        if opening_cash_repo.needs_onboarding(conn):
            page.add(
                build_onboarding(
                    conn, session, on_done=lambda: enter_shell(session), page=page
                )
            )
            return
        enter_shell(session)

    def enter_shell(session: Session) -> None:
        page.clean()
        page.add(build_shell(page, conn, session, on_logout=show_picker))

    def show_picker() -> None:
        page.clean()
        page.add(build_user_picker(page, conn, on_user_selected))

    show_picker()


if __name__ == "__main__":
    ft.app(main)
