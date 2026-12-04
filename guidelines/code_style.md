# Code Style

> Conventions and patterns for writing code in this project: language,
> formatting, naming, module structure, error handling. It covers *how* code is
> written — not what the code currently does (`docs/dev/`) and not how the
> system is structured at a high level (`architecture.md`).

## Language

- **UI-facing text is Spanish.** Every label, button, hint, confirmation and
  error message the shop user reads lives in `app/ui/strings_es.py` and is
  referenced by name from the view. No user-facing literal is written inline in
  a view.
- **Everything else is English**: identifiers, table and column names,
  docstrings, comments, log messages, commit messages, `guidelines/`, `docs/`
  (including `docs/user/`) and plans.
- The boundary is per layer, never mixed inside one. A DB column is never
  Spanish; a UI string is never English.

## Formatting & tooling

- **ruff** is the only linter; configuration lives in `pyproject.toml`
  (`line-length = 100`, `target-version = "py311"`, rules `E,F,I,W,UP,B`, with
  `E501` ignored).
- Run it over the whole repository: `uv run ruff check .` (the same command CI
  runs). Fix findings rather than adding ignores.
- **pytest** is the test runner, configured in `pyproject.toml` with
  `testpaths = ["tests"]` and `pythonpath = ["."]`.
- Every module that uses modern annotations starts with
  `from __future__ import annotations`, like the existing files.

## Naming conventions

- Modules, functions, variables, tables and columns: `snake_case`. Classes and
  dataclasses: `PascalCase`. Constants: `UPPER_SNAKE_CASE`.
- Domain terms come from the Glossary in `architecture.md` (`logical_id`,
  `superseded_at`, `stock_movements`, `cash_counts`). Use them exactly.
- Repository functions read as the operation they perform: `create_sale`,
  `edit_sale`, `void_sale`, `reassign_sale_user`, `record_cash_count`,
  `mark_debt_paid`, `record_partial_payment`.
- Repository-private helpers take a leading underscore (`_next_logical_id`,
  `_supersede`).
- Strings module keys are `SCREAMING_SNAKE_CASE` prefixed by screen (`SALES_`,
  `EXPENSES_`, `AUDIT_`, `EXPORT_`).
- View modules expose `build(...)`; controllers are `*_controller.py` and expose
  pure functions.

## Module/file structure

- One repository module per entity under `app/db/repositories/`; one view per
  screen under `app/ui/views/` with its controller next to it; shared widgets
  under `app/ui/components/`.
- Module docstring first: what the module is for and the constraint it respects,
  in a few lines.
- Order inside a module: docstring, `from __future__ import annotations`,
  standard library, third-party, first-party imports (ruff's isort rule
  enforces the grouping), then constants, then functions and classes.
- Repository write functions follow the same skeleton: validate, `with
  transaction(conn):`, insert the header, insert its dependents, return
  `rowid(cur)`.
- Imports go downward through the layers (`ui` → `services` → `domain` → `db`).
  There are two deliberate exceptions, both to reuse text: `app/db/connection.py`
  and `app/services/excel_export.py` import from `app/ui` (the strings module,
  and `audit_controller` for the audit sentences). Do not add a third: a lower
  layer reaching into a screen is a design smell.
- Views never issue SQL; only repositories write.

## Error handling

- **Validation errors are domain exceptions.** `app/domain/validation.py`
  defines `ValidationError` and its subclasses (`PaymentTotalMismatch`,
  `CreditSaleWithPayments`, `NonCreditSaleWithoutPayments`,
  `PartialPaymentTooLarge`, `ExpenseWithoutPayments`, `InvalidExpensePayment`).
- **The domain layer raises English diagnostics** naming the rule that failed
  ("Payment sum does not match sale total: …"), because they also serve tests
  and logs. **Turning that into Spanish is the view layer's job**:
  `sales_controller.translate_write_error` maps exception types to Spanish
  strings. The debt screens currently interpolate the raw message into a Spanish
  prefix, so an English sentence can reach the user there — a gap to close, not
  a pattern to copy.
- **Refuse loudly rather than silently.** A write against a read-only ledger
  raises `ReadOnlyLedgerError` before any SQL runs; an archived file with a newer
  schema raises `ArchivedLedgerTooNewError` instead of guessing.
- **Never swallow an exception in a write path.** Let it propagate so the
  transaction rolls back. Work that must not block the app (the startup backup)
  catches, logs with `logger.warning(..., exc_info=True)` and continues.
- Logging uses module-level `logging.getLogger(__name__)`; user-visible status
  goes through the view's status text, not through logging.

## Security & secrets

- The app has **no network code, no credentials and no telemetry**. A remote
  call, analytics hook or sync feature revises the Brief first.
- The ledger file is user data in the user's own profile folder. Never commit it,
  a backup, or `dev-data/`; `.gitignore` covers those paths.
- No secret belongs in the repository, in `strings_es.py`, in a migration or in a
  workflow file. The CI workflows use only the repository's own default token.
- Untrusted input is what the user types: parse it in a controller, validate it
  in the domain, and always pass values to SQL as bound parameters — never
  interpolate them into a statement string.
- Destructive-looking actions (void, archive-and-new-ledger, opening an archived
  file) confirm first and are never automated.

## Patterns to follow

- **Insert a new version and mark the old superseded** for any edit; **a new
  version with `deleted_at`** for any void. Copy the shape from `sales.py` and
  `expenses.py` rather than inventing another.
- **Function-per-operation in the repository**, called by one controller action;
  the controller owns user input, the repository owns the invariant.
- **Reads through list/aggregate helpers** (`list_current_sales`,
  `compute_available_cash`, `list_audit_events`). A view needing a new shape gets
  a new repository or domain function, not a query of its own.
- **Pure controllers** for view logic testable without Flet (date parsing,
  payment-split arithmetic, summary sentences).
- **One strings module**: add a key there before using a new label.
- **Explicit `as_of`/range parameters** on derived queries, so one function
  serves the banner, a cash count and the export.

## Patterns to avoid

- `UPDATE`/`DELETE` against business tables, including "just this once" fixes;
  `INSERT OR REPLACE` on a versioned row is the same violation in disguise.
- A "current stock"/"current balance"/"total" column that is written and read
  back later.
- Computing a historical total by joining to the current price table instead of
  using the stored snapshot.
- Storing a physical `id` where a `logical_id` reference belongs.
- Any ORM, query builder or schema-generation library.
- Inline Spanish literals in a view; English identifiers in the DB layer.
- Multi-table writes split across transactions, or a commit inside a helper whose
  caller already opened one.
- Catch-all `except Exception: pass` around business writes.
- Caching query results in module-level state to "speed up" a screen.
