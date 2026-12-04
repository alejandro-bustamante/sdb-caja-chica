# Configuration and files

> The settings and files the app reads and writes at runtime: the environment
> override, the platform default folders, the files it creates and the SQLite
> pragmas it uses. It does not cover code conventions (`guidelines/code_style.md`)
> or the pipeline (`guidelines/delivery.md`).

## Environment variables

| Variable | Type | Meaning |
|---|---|---|
| `SDB_CAJA_CHICA_DATA_DIR` | Path | Overrides the folder that holds the ledger. The ledger is always `<dir>/ledger.db`. Created if it does not exist. |

There are no other runtime settings: no configuration file, no CLI flags, no
credentials, no network endpoints.

## Where the ledger lives

`resolve_db_path()` in `app/main.py` decides, in this order:

1. `SDB_CAJA_CHICA_DATA_DIR`, when set.
2. **Packaged executable** (frozen build): the per-user application-data folder —
   `%LOCALAPPDATA%\SDB Caja Chica\` on Windows (falling back to
   `~/AppData/Local/SDB Caja Chica/`), `$XDG_DATA_HOME/SDB Caja Chica/`, or
   `~/.local/share/SDB Caja Chica/`.
3. **Running from source** without the override: `./dev-data/` inside the
   repository, which is git-ignored so development never touches real data.

## Files the app creates

All of them are in the data folder.

| Path | What it is |
|---|---|
| `ledger.db` | The live ledger. One SQLite file, one continuous history. |
| `ledger.db-wal`, `ledger.db-shm` | SQLite's WAL sidecars, present while the app is open. Never copy the ledger without checkpointing first — the app's own backup does that. |
| `backups/ledger_daily_backup.db` | The rolling daily backup: refreshed once per day at startup, replacing the previous day's file. Written under a temporary name and swapped in with `os.replace`. |
| `ledger_backup_YYYYmmdd_HHMMSS.db` | An on-demand copy made by "Copiar respaldo" from the menu. Kept until you delete it. |
| `ledger_YYYYMMDD_HHMMSS.db` (`_1`, `_2`, … on collision) | A new, empty ledger created by "Archivar y empezar un nuevo libro". The previous file stays in the folder exactly as it was. |

A ledger opened through "Abrir ledger archivado…" is copied into the system
temporary folder and migrated there; the copy is deleted when the archive view
closes and the original is never modified.

## SQLite pragmas

Set by `open_connection()` in `app/db/connection.py` for every writable
connection:

- `PRAGMA journal_mode = WAL`
- `PRAGMA foreign_keys = ON`
- `PRAGMA synchronous = FULL`
- `isolation_level=None`, so transactions are explicit (`BEGIN`/`COMMIT`) and
  managed only by the `transaction()` helper.

A read-only connection (an opened archive) adds `PRAGMA query_only = ON` and
opens the file through a `file:…?mode=ro` URI.

## Schema version

`schema_version` holds one row per applied migration (append-only; current
version is `MAX(version)`). Migrations live in `app/db/migrations/` as numbered
`.sql` files and are applied on startup; `app/db/schema.sql` is a reference copy
of the resulting shape and is not executed.

An archived file whose `schema_version` is higher than the app's newest
migration is refused rather than downgraded.

## Web demo

The hosted build has no configuration: it runs in Pyodide with an in-memory
SQLite database that is migrated and seeded on every page load, and nothing it
writes survives a reload.
