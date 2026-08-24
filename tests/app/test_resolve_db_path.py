"""Tests for the ledger path resolution in packaged vs dev environments."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

from app.main import APP_NAME, LEDGER_FILE_NAME, resolve_db_path


def test_env_override_wins(monkeypatch, tmp_path):
    monkeypatch.setenv("SDB_CAJA_CHICA_DATA_DIR", str(tmp_path))
    assert resolve_db_path() == tmp_path / LEDGER_FILE_NAME


def test_dev_default_is_dev_data_dir():
    expected = Path(__file__).resolve().parents[2] / "dev-data" / LEDGER_FILE_NAME
    assert resolve_db_path() == expected


def test_frozen_uses_local_app_data(monkeypatch, tmp_path):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.delenv("SDB_CAJA_CHICA_DATA_DIR", raising=False)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert resolve_db_path() == tmp_path / APP_NAME / LEDGER_FILE_NAME


def test_frozen_windows_falls_back_without_local_app_data(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.delenv("SDB_CAJA_CHICA_DATA_DIR", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))

    resolved = resolve_db_path()

    assert resolved == (
        tmp_path / "AppData" / "Local" / APP_NAME / LEDGER_FILE_NAME
    )


@pytest.mark.parametrize("frozen", [True, False])
def test_parent_folder_is_created(monkeypatch, tmp_path, frozen):
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)
    monkeypatch.setenv("SDB_CAJA_CHICA_DATA_DIR", str(tmp_path / "a" / "b"))
    resolved = resolve_db_path()
    assert resolved.parent.is_dir()
