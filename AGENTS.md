# AGENTS.md

Read `guidelines/workflow.md` before making any change.

## Purpose

A desktop ledger for a small shop that replaces the spreadsheet it previously
used to track sales, stock, expenses, fiado debts and the cash/QR balance —
keeping a complete, immutable history of every record so an accidental edit or
deletion can never destroy what the shop actually did.

## Brief

The Brief is the source of truth for what this project is. Nothing outside
Scope gets built, and nothing listed as a Non-goal gets built without revising
this section first.

### Target user

The owner of a small side business (a petty-cash shop) and the two or three
people who work the register. They use it daily on a Windows desktop, offline,
with no accounts or passwords — only a name picked at start-up. Their previous
tool was a spreadsheet, and their expectation is that it keeps working the way
the spreadsheet did, minus the data loss.

### Scope

- Catalog of products with an append-only price history; a product can be
  deactivated without losing its history.
- Sales paid in cash, by QR, split across both, or on credit ("fiado") with a
  free-text customer name and an optional note. A sale line stores the price
  actually applied, and can carry a hidden manual override.
- Restock batches ("lote"): products and quantities, with an optional linked
  expense for the money that left the register.
- Free-form expenses, paid in cash, by QR or split, editable and voidable.
- Debt collection: one click to mark a credit sale fully paid, or a partial
  payment ("abono").
- Cash counts ("arqueo"): a snapshot of counted vs. expected cash, recorded
  with its difference and never corrected afterwards.
- A derived balance — cash, QR and total available — as the most prominent
  number on the main screen.
- Excel export over a chosen date range: sales, expenses, debts, balance and
  audit sheets.
- An audit trail screen: who changed what and when, read-only, filterable and
  exportable.
- Ledger lifecycle: manual backup, archive-and-start-a-new-ledger, and
  read-only browsing of an archived ledger file.
- Delivery as a Windows executable, plus a static web demo of the same app with
  an in-memory demo ledger.

### Non-goals

Explicitly out of scope; each needs a Brief revision, not a pull request.

- Cost, margin or profit tracking of any kind.
- A customer database, customer accounts, or authentication beyond the
  name-only user picker (no passwords, no roles, no multi-device access).
- Shift or schedule concepts in the UI or the data model; shift assignment is
  informal and stays outside the app.
- An automatic time-based (e.g. yearly) database split; the only way to start a
  new ledger file is the explicit archive action.
- Reporting or analytics beyond the export sheets.
- Any write path into an archived ledger, importing archived data back into a
  live ledger, or merging two ledgers.
- Reconciling, correcting or annotating a recorded cash-count discrepancy.
- Multi-user concurrent access beyond what SQLite + WAL gives a single local
  desktop user; no server, sync or network feature.
- Packaging for any platform other than Windows.
- Full UI automation or end-to-end test suites; the interactive paths are
  covered by the manual QA pass.

### Success criteria

Observable, checkable:

- The shop records its daily sales, expenses, restocks, debts and cash counts in
  the app instead of the spreadsheet, without a parallel copy.
- Every sale, expense, restock, debt payment and cash count is traceable to the
  person who did it and the moment it happened, including every edit and void,
  and no correction erases the value it replaced.
- The available balance on screen matches an independent hand recount of the
  drawer, or the difference is recorded as-is in a cash count.
- The exported workbook for a date range agrees, to the cent, with what the
  screens show for the same range.
- An archived ledger file opened in the app is byte-for-byte identical after
  being browsed and exported from.

## Commands

- Build (Windows executable): `uv run flet build windows`
- Build (web demo): `uv run flet publish --base-url /sdb-caja-chica/ --route-url-strategy hash`
- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Run: `uv run python -m app.main`

## Critical constraints

Each of these is developed in the guideline named after it; none has a
carve-out.

- **Never `UPDATE` or `DELETE` business data.** An edit is a new row with the
  same `logical_id` and `version + 1`, with `superseded_at` stamped on the old
  row; a delete is a new version with `deleted_at` set. Only `users` and the
  `products.active` flag may be updated in place, plus one-time backfills inside
  a migration; `schema_version` is insert-only. Details:
  `guidelines/architecture.md`.
- **Never store stock or money as a mutable value.** Derive every total by
  summing the ledger tables at query time; no "current stock" or "current
  balance" column, cache or in-memory running total.
- **No ORM, no query builder.** Raw `sqlite3` and one repository module per
  entity, so the append-only pattern stays visible in the SQL.
- **Every multi-table write sits in one explicit transaction**, and **the acting
  user is an explicit argument of every business-data write** and is recorded on
  the row.
- **UI text is Spanish and lives only in `app/ui/strings_es.py`.** Everything
  else — identifiers, schema, comments, `docs/`, `guidelines/`, plans, commit
  messages — is English.
- **Schema changes ship as a new numbered file in `app/db/migrations/`**, applied
  through `schema_version`. `app/db/schema.sql` is a reference copy kept in sync,
  never a migration, and a past migration is never edited.
- **Never write to an archived ledger file**, never migrate the original in
  place, and never merge or import archived data into a live ledger.
- **Never add a Non-goal.** Cost/margin, customer accounts, shifts, an automatic
  ledger split, extra reporting: revise the Brief first.
- **Keep the UI invariants**: the acting user is always visible, the balance is
  the most prominent number, the price override stays a secondary control, "mark
  paid" stays one click and abono stays available. `guidelines/design.md`.
- **Never commit the ledger, its backups, `dev-data/`, or any credential.**

## Where to find things

| Need | Location |
|---|---|
| Project brief: problem, user, scope, non-goals, success criteria | This file, above |
| Method: source of truth, workflow, standing rules | `guidelines/workflow.md` |
| System architecture, boundaries, data flow, data model rules, glossary | `guidelines/architecture.md` |
| Code conventions, language, patterns, error handling, secrets | `guidelines/code_style.md` |
| Testing philosophy and tooling, coverage expected | `guidelines/testing.md` |
| UI/UX: design system, interaction principles, accessibility | `guidelines/design.md` |
| CI/CD, environments, packaging, versioning and releases | `guidelines/delivery.md` |
| Non-functional requirements: integrity, performance, privacy, compatibility | `guidelines/non_functional.md` |
| How documentation is organized and maintained | `guidelines/documentation.md` |
| How the code currently works (user-facing) | `docs/user/` |
| How the code currently works (developer-facing) | `docs/dev/` |
| Active implementation plans (completed plans live only in git history) | `plans/<slug>/plan.md` |
| Adversarial code and design review procedure | `.agents/skills/ledger-code-reviewer/` |
