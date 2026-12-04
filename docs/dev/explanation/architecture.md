# How the code works (as built)

> The current implementation of the Small Shop Sales Ledger: which module does
> what today, how a request moves through it, and where the non-obvious
> machinery lives. The *intended* structure and the rules it must respect are in
> `guidelines/architecture.md`; where this file and that one disagree, the
> guideline states the target and this file describes what exists.

## Entry points

| Entry point | Runs | Notes |
|---|---|---|
| `app/main.py`, `python -m app.main` | The desktop app. | Resolves the ledger path, migrates it, takes the daily backup, then mounts the user picker. |
| `main.py` (repository root) | The entry module of the web build. | Under Pyodide it first loads the `sqlite3` package and seeds the demo ledger when the file it opens is empty, then calls `app.main.main` through `ft.app`. On desktop it behaves like `app.main`. |
| `app/db/demo_seed.py` | The hosted demo only. | Fills a brand-new in-memory ledger through the normal repositories: two users, a catalog, a restock with its expense, cash/QR/credit sales, a partial collection, an expense and a cash count. |

## Runtime shape

`app/main.py` holds the connection for the process. `app/ui/shell.py` builds the
frame that stays mounted for the whole session: the header (current-user bar or
read-only banner, menu, balance banner), the navigation rail and one content
area. The shell owns a small `_ConnectionHolder` so two actions can swap the
connection under every screen without a restart — archiving into a new ledger,
and opening an archived one read-only.

The screens are built on demand by `_VIEW_BUILDERS` and receive
`(conn, session, on_change, page)`. `app/ui/session.py` carries the acting user
and the `read_only` flag; `app/ui/archive.py` holds the archive lifecycle
(stage a migrated copy, open it read-only, restore the live connection and
delete the copy on close).

| Screen | Module |
|---|---|
| Ventas | `views/sales.py` + `sales_controller.py` |
| Catálogo | `views/catalog.py` + `catalog_controller.py` |
| Reponer stock | `views/restock.py` + `restock_controller.py` |
| Gastos | `views/expenses.py` + `expenses_controller.py` |
| Fiado | `views/debts.py` + `debts_controller.py` |
| Arqueo | `views/cash_counts.py` + `cash_counts_controller.py` |
| Exportar | `views/export.py` + `export_controller.py` |
| Auditoría | `views/audit.py` + `audit_controller.py` |

Every write control on those screens is mounted only when
`session.read_only` is false, which is what makes an archived ledger browsable
but unchangeable; the audit screen and the export have no write control at all.

`views/onboarding.py` (opening cash) and `views/user_picker.py` run before the
shell. Shared widgets live in `ui/components/`: `balance_banner.py`,
`user_bar.py`, `archive_banner.py`, `payment_split.py` and `calendar_picker.py`
(a hand-rolled month grid, because Flet's `DatePicker` renders blank in the web
client).

## Persistence layer

- `app/db/connection.py` is the only place a connection is configured. It sets
  `journal_mode = WAL`, `foreign_keys = ON` and `synchronous = FULL`, exposes
  `transaction(conn)` (an explicit `BEGIN`/`COMMIT`/`ROLLBACK` context manager
  that refuses to start on a read-only connection), and runs migrations.
- Migrations are numbered SQL files in `app/db/migrations/`, applied in order,
  each in its own transaction, and recorded in `schema_version`. The runner
  splits a script into statements and executes them one at a time so a failure
  rolls back the whole file instead of leaving half a migration applied.
- `migrate()` closes its connection explicitly: a leaked WAL connection would
  checkpoint — and therefore modify — the file it was opened against, which
  matters for the read-only archive path.
- `app/db/schema.sql` is a reference copy of the resulting shape for readers. It
  is never executed by the app.
- The archive path uses two further guards: `prepare_archived_copy()` copies the
  file (and any `-wal`/`-shm` sidecars) into a temp folder, checkpoints and
  migrates *the copy*, and refuses a file whose `schema_version` is newer than
  this build (`ArchivedLedgerTooNewError`); `open_readonly_connection()` opens
  the copy with the SQLite URI `mode=ro` plus `PRAGMA query_only = ON`.

## Repositories

One module per entity under `app/db/repositories/`:

| Module | Owns |
|---|---|
| `sales.py` | Sale versions, their items, payments and the stock movements they imply. |
| `expenses.py` | Expense versions and their payment split. |
| `batches.py` | Restock batches, their items, and resolving the linked expense by `logical_id`. |
| `debts.py` | Open and settled credit sales, full and partial collections. |
| `products.py` | The catalog and its append-only price history. |
| `cash_counts.py` | Cash-count snapshots. |
| `opening_cash.py` | The one-time drawer amount and whether onboarding is due. |
| `users.py` | The name-only user list. |

Sales are the most involved: creating, editing, voiding or reassigning a sale
inserts a new version and rebuilds that version's own items, payments and stock
movements, reversing the previous version's stock effect, so the net effect of a
`logical_id` reflects only its current version. A credit sale that already has
collections cannot be re-versioned (`ValidationError`), which is why summing the
collected debt payments needs no join back to the current version.

## Domain and services

- `app/domain/balance.py` — the derived arithmetic: `compute_available_cash`,
  `compute_available_qr`, `compute_total_available`, `compute_expected_cash`,
  `compute_range_totals`, `compute_current_stock`, `format_cents`. Every function
  is a read-only SELECT over ledger tables, taken `as_of` a timestamp where the
  caller needs a historical figure.
- `app/domain/validation.py` — `ValidationError` and its specific subclasses,
  plus `validate_sale_payments`, `validate_expense_payments` and
  `validate_partial_payment`. Messages come from `strings_es`.
- `app/domain/audit.py` — `AuditEvent`, `AuditFilters`, `list_audit_events`,
  `count_audit_events`: a derived union over the append-only tables that
  classifies each event as registro / edición / eliminación. Nothing is logged
  separately, so an audit entry cannot drift from the data. Known limitation:
  `products.active` is a plain mutable flag, so activating or deactivating a
  product produces no audit event.
- `app/domain/types.py` — the small dataclasses crossing layer boundaries
  (`SaleItemInput`, `SalePaymentInput`, `ExpensePaymentInput`, `User`,
  `ProductWithCurrentPrice`, `StockMovementInput`).
- `app/services/excel_export.py` — `export_range` (five sheets over a date range)
  and `export_audit_events` (one sheet over the audit screen's live filters).
- `app/services/backup.py` — `backup_database` (timestamped on-demand copy),
  `ensure_daily_backup` (one rolling copy per day, written to a temp name and
  swapped in with `os.replace`), `next_archive_path` (a fresh timestamped ledger
  filename). Each copy is preceded by `PRAGMA wal_checkpoint(TRUNCATE)` so the
  file is self-contained.

## Tests

`tests/` mirrors the layers: `tests/repositories/`, `tests/domain/`,
`tests/db/` (migrations and the archive machinery), `tests/app/` (entry path,
export, backup, archive session), `tests/ui/` (controllers, view smoke tests,
read-only views). `tests/conftest.py` provides a migrated temp database per test;
there is no mocking framework — a Flet page is replaced by a small stub object.
See `guidelines/testing.md` for what each kind of change must cover.
