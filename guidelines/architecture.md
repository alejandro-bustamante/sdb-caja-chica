# Architecture

> The intended architecture of this system — the structure to build toward and
> maintain — plus the project's canonical vocabulary. It is a standing document
> of intent: it changes when the target architecture or the vocabulary changes,
> not with every feature. It does not describe the current implementation (that
> is `docs/dev/explanation/architecture.md`) nor how code is written
> (`guidelines/code_style.md`). Disagreements between code, `docs/` and
> `guidelines/` are resolved as in `guidelines/documentation.md`.

## Components

A single Python desktop process, organized in four layers that only depend
downward:

| Layer | Module root | Responsibility |
|---|---|---|
| UI | `app/ui/` | Flet screens (`views/`), shared widgets (`components/`), the shell that hosts them, the Spanish string table (`strings_es.py`), the theme, and the session/archive state. |
| Services | `app/services/` | Operations that span entities or touch files: the Excel export workbook and the backup / archive ledger files. |
| Domain | `app/domain/` | Pure calculations and rules with no SQL of their own: derived balances and stock, payment validation, the audit event query, shared value types. |
| Persistence | `app/db/` | The SQLite connection, transaction discipline and migration runner (`connection.py`), and one raw-SQL repository module per entity (`repositories/`). |

`app/main.py` is the composition root: it resolves the ledger file, runs
migrations, takes the startup backup and mounts the shell. `main.py` at the
repository root is the web (Pyodide) entry point produced for `flet publish`;
it loads Pyodide's SQLite package and seeds the demo ledger before handing
control to `app.main.main`.

## Boundaries

- **Repositories own every SQL statement that writes.** No other layer issues
  `INSERT`, `UPDATE` or `DELETE`, and no other layer opens a transaction.
- **Only `app/db/connection.py` configures a connection.** PRAGMAs,
  transactions, migrations and the read-only guards live there and nowhere
  else; a second `sqlite3.connect` outside the backup/checkpoint helpers is a
  defect.
- **Domain stays database-agnostic in spirit, not in signature.** Functions
  such as the balance and audit queries take a connection and run read-only
  `SELECT`s; they never write and never cache a result.
- **Services orchestrate, they do not re-implement rules.** The export reads
  through domain/repository helpers so the workbook and the screens cannot
  disagree; backup and archive only copy and create files.
- **Views wire widgets; controllers hold view logic.** Date parsing, payment
  split arithmetic and audit summary sentences live in `*_controller.py`
  modules or `common_controller.py`, free of Flet imports, so they are
  testable without a UI.
- **The vocabulary boundary is deliberate:** concepts are English in code and
  schema (`is_credit`, `cash_counts`, `batches`) and Spanish only in the strings
  the user reads ("fiado", "arqueo", "lote").

## Data flow

1. The user picks a name on the user picker; that becomes the session's acting
   user, which every write downstream receives as an explicit argument.
2. A screen's controller validates input (payment totals, required fields) and
   calls one repository function.
3. The repository opens a single transaction, inserts the header version and
   its dependent rows, and appends the stock/money movements that the operation
   implies.
4. The screen reloads: reads go through repository list functions and the
   domain queries, so the balance and the lists are always recomputed from the
   ledger rather than patched in place.
5. Export and audit read the same derived data over a date range or filter set
   and never introduce a second source of truth.

## Data & persistence

One SQLite file per ledger, in a per-user application folder, plus a rolling
daily backup and archived ledger files next to it.

- **Versioned entities** (`sales`, `expenses`) carry `logical_id`, `version`,
  `superseded_at` and `deleted_at`. The current state of a logical record is
  its highest version; history is every row with that `logical_id`. An edit
  inserts version + 1 and stamps `superseded_at` on the previous row; a void
  inserts a new version with `deleted_at` set. Nothing is ever overwritten or
  hard-deleted.
- **Append-only histories** (`product_prices`, `debt_payments`,
  `stock_movements`, `cash_counts`, `opening_cash`) are insert-only ledgers.
  A price change supersedes the previous price row; a cash count is a snapshot
  that is never recomputed.
- **Derived values are never stored.** Stock is the sum of a product's
  `stock_movements`; available cash, QR and total are summed from sales,
  payments, debt collections, expenses and opening cash at query time.
- **Snapshots vs. references.** A value frozen at write time
  (`sale_items.unit_price_applied`) is stored and never recomputed from current
  catalog data. A pointer to another versioned entity
  (`batches.expense_logical_id`) stores the target's `logical_id`, not a
  physical `id`, and is resolved to the current version at read time; it is
  intentionally not a SQL foreign key, so the writing repository validates
  that the target exists.
- **Money is integer cents**, quantities integers, times Unix seconds.
  `connection.now()` writes those seconds into every `timestamp` column; the
  version markers (`valid_from`, `superseded_at`, `deleted_at`,
  `schema_version.applied_at`) are TEXT columns holding the same integer value.
- **Reference tables** (`users`, `products`) are plain mutable rows; the single
  permitted side effect is toggling `active`.
- **Schema changes** ship as a new numbered file in `app/db/migrations/`,
  applied once through the `schema_version` log at startup. `app/db/schema.sql`
  is a human-readable reference copy of the current shape and is updated in the
  same change, never treated as a migration. A migration may backfill a new
  column; runtime repositories still never update business data.
- **Retention** is explicit: a ledger is archived only by the "archive and
  start a new ledger" action, which leaves the old file untouched and switches
  the running app to a new, empty one. There is no automatic split and no
  cross-file query.

## External dependencies

- **Flet** for the desktop UI and the Pyodide web build; the app ships no web
  server of its own.
- **SQLite** through the standard library `sqlite3` module — no ORM, no
  database server.
- **openpyxl** for the Excel export.
- **Pyodide** (browser only), including its `sqlite3` package, for the hosted
  demo.
- **uv** for dependency management; **ruff** for linting; **pytest** for tests.
- **GitHub Actions** for CI, the Windows executable build and the Pages demo.

## Key constraints

These are architectural, not stylistic. Breaking one is a design change, not a
refactor.

1. **No `UPDATE`/`DELETE` on business data.** The only in-place updates allowed
   are `users`, the `products.active` flag and `schema_version`, plus one-time
   backfills inside a migration.
2. **No cached stock or balance.** No column may hold a current total that is
   written and later read back; totals are summed from the ledger tables.
3. **No ORM.** Raw `sqlite3` plus a thin repository layer, so the append-only
   pattern stays visible and enforceable in the SQL itself.
4. **One transaction per operation.** A multi-table write either lands whole or
   not at all; a repository function never leaves a partial state reachable.
5. **The acting user is always explicit.** No write function may infer, default
   or look up the user implicitly.
6. **An archived ledger is read-only, permanently.** The app never writes to an
   archived file, never migrates the original in place, and never reports
   across two files — an old period is answered by opening it read-only.

## Glossary

Use these terms in code identifiers, in `docs/` and in plans. When a term is
missing or ambiguous, add it here before choosing a name.

| Term | Meaning in this project | Notes |
|---|---|---|
| Ledger | One SQLite database file holding the whole business history of a period. | "Book" appears only in the UI ("libro"). A ledger never spans two files. |
| Logical id | The stable identity of a versioned record across all of its versions. | `logical_id`; references between entities point at this, never at a physical `id`. |
| Version | One immutable row of a versioned record. | `(logical_id, version)` is unique; version + 1 is always a new row. |
| Superseded | The marker on a version that has been replaced by a later one. | `superseded_at`; a superseded row is history, not current state. |
| Void (anular) | A soft delete: a new version whose `deleted_at` is set. | Not a `DELETE`; the voided version stays readable. |
| Snapshot | A value frozen at write time and never recomputed. | `unit_price_applied`, a cash count's counted/expected/difference. |
| Reference | A pointer to another entity's current state, resolved at read time. | `batches.expense_logical_id`; not a SQL foreign key. |
| Stock movement | One signed entry in a product's stock ledger. | Positive from a batch, negative from a sale; stock is their sum. |
| Batch (lote) | A restock event with its items and an optional linked expense. | Purely logistical: it carries no price or cost. |
| Credit sale (fiado) | A sale with no payments yet, carrying a required customer name. | Its outstanding amount is what the UI calls a debt. |
| Debt | The outstanding balance of one credit sale: total minus its collections. | Not a separate entity and not a customer account. |
| Collection (abono) | A `debt_payments` row reducing a credit sale's outstanding amount. | Full settlement is the one-click path; abono is the partial one. |
| Cash count (arqueo) | A snapshot comparing counted cash with expected cash at that moment. | Recorded as-is; never corrected or reconciled later. |
| Expected cash | The derived cash balance at the instant of a cash count. | Computed, stored on the snapshot, never recalculated. |
| Opening cash | The one-time "money already in the drawer" row of a new ledger. | Inserted once by onboarding; amount 0 is an explicit choice. |
| Archived ledger | A previous ledger file kept as-is after the archive action. | Read-only when opened in the app; never modified or migrated in place. |

**Terms to avoid:** "current stock" and "current balance" (they name values
that must never be stored); "delete" for business records (say void);
"customer" as an entity (a credit sale has a free-text name, nothing more);
"profit", "cost" and "margin" (deliberately not modelled); "shift" (deliberately
not modelled).
