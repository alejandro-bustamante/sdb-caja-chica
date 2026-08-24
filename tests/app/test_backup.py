"""Unit tests for the on-demand backup / archive services (plan-03 Task 7)."""

from __future__ import annotations

import os
import sqlite3
import time

from app.db.repositories.users import create_user
from app.services import backup


def test_backup_database_folds_pending_writes(db_path, conn, tmp_path):
    """Backup is a self-contained copy that includes writes still in the WAL."""
    create_user(conn, "Blanca")
    destination = backup.backup_database(db_path, tmp_path / "backups")

    assert destination.exists()
    assert destination.name.startswith("ledger_backup_")
    assert destination.suffix == ".db"

    copied = sqlite3.connect(str(destination))
    try:
        count = copied.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        copied.close()
    assert count == 1


def test_backup_database_creates_missing_backup_dir(db_path, tmp_path):
    nested = tmp_path / "a" / "b" / "c"
    destination = backup.backup_database(db_path, nested)
    assert destination.parent == nested
    assert destination.exists()


def test_next_archive_path_returns_unused_timestamped_name(tmp_path):
    first = backup.next_archive_path(tmp_path)
    assert first.name.startswith("ledger_")
    assert first.suffix == ".db"
    assert not first.exists()

    first.touch()
    second = backup.next_archive_path(tmp_path)
    assert second != first
    assert not second.exists()


def test_ensure_daily_backup_creates_selfcontained_copy(db_path, conn, tmp_path):
    create_user(conn, "Alice")
    conn.commit()
    backup_dir = tmp_path / "backups"
    destination = backup.ensure_daily_backup(db_path, backup_dir)
    assert destination is not None
    assert destination == backup_dir / backup.DAILY_BACKUP_FILE_NAME
    assert destination.exists()
    copied = sqlite3.connect(str(destination))
    try:
        count = copied.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        copied.close()
    assert count == 1


def test_ensure_daily_backup_skips_when_already_backed_up_today(
    db_path, conn, tmp_path
):
    create_user(conn, "Alice")
    conn.commit()
    backup_dir = tmp_path / "backups"
    first = backup.ensure_daily_backup(db_path, backup_dir)
    create_user(conn, "Second")
    conn.commit()

    second = backup.ensure_daily_backup(db_path, backup_dir)

    assert second is None
    copied = sqlite3.connect(str(first))
    try:
        count = copied.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    finally:
        copied.close()
    assert count == 1


def test_ensure_daily_backup_overwrites_stale_backup(db_path, conn, tmp_path):
    create_user(conn, "Alice")
    conn.commit()
    backup_dir = tmp_path / "backups"
    destination = backup.ensure_daily_backup(db_path, backup_dir)
    assert destination is not None
    two_days_ago = time.time() - 2 * 24 * 60 * 60
    os.utime(destination, (two_days_ago, two_days_ago))
    create_user(conn, "Later")
    conn.commit()

    result = backup.ensure_daily_backup(db_path, backup_dir)

    assert result == destination
    copied = sqlite3.connect(str(destination))
    try:
        names = [row[0] for row in copied.execute("SELECT name FROM users")]
    finally:
        copied.close()
    assert names == ["Alice", "Later"]
    assert not destination.with_name(destination.name + ".tmp").exists()


def test_ensure_daily_backup_replaces_broken_file(db_path, conn, tmp_path):
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    stale = backup_dir / backup.DAILY_BACKUP_FILE_NAME
    stale.write_bytes(b"not a database")
    two_days_ago = time.time() - 2 * 24 * 60 * 60
    os.utime(stale, (two_days_ago, two_days_ago))

    result = backup.ensure_daily_backup(db_path, backup_dir)

    assert result == stale
    copied = sqlite3.connect(str(result))
    try:
        tables = copied.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table'"
        ).fetchone()[0]
    finally:
        copied.close()
    assert tables > 0
