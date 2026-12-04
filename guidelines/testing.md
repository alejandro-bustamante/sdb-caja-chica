# Testing

> What gets tested, how, and with what tooling, including what must be covered
> before a change counts as done. It covers testing philosophy and setup — not a
> log of the tests that currently exist.

## Philosophy

The product's only promise is that recorded business data is never lost or
silently altered, so **the append-only invariants and the derived arithmetic
are tested directly, at the repository and domain level, against a real
SQLite file** — no mocked database, no in-memory stand-in for `sqlite3`.

Above that level the target is breadth, not depth: every screen must build
without raising against a migrated test ledger, and view logic that can be
tested without Flet is extracted into a controller so it can be. There is no
end-to-end/UI automation and none is planned; the interactive paths are covered
by the manual QA pass in `docs/dev/how-to/manual-qa.md`.

## Tooling

- **pytest** (`uv run pytest`), configured in `pyproject.toml`.
- Fixtures come from `tests/conftest.py`: `db_path` (a freshly migrated temp
  file), `conn` (an open WAL connection to it), `user_id` and `other_user_id`
  (two active users); the same module also exposes a `make_product()` helper.
  Each test gets its own database file under `tmp_path`.
- No mocking framework. Where a Flet `Page` is needed, tests use a tiny
  hand-written stub object exposing only the methods the code calls.
- No coverage tool is configured; coverage is judged by what a change touches,
  per the section below.

## Levels of coverage expected

Checked at the verification step of `guidelines/workflow.md`. A change is not
done until the matching rows are covered.

| Change | Required evidence |
|---|---|
| New or changed repository function | A test in `tests/repositories/` that exercises the real SQL: the rows written, the versions created, `superseded_at`/`deleted_at` set as expected, and that stock/balance moved by the right amount. |
| New or changed derived calculation (balance, stock, range totals, audit query) | A test in `tests/domain/` covering the boundary cases the formula cares about (voids, edits, credit sales, split payments, `as_of` cut-offs). |
| New migration | A test in `tests/db/test_migrations.py`-style that migrates an empty file to the current version and asserts the resulting shape/version; an existing ledgers' data must survive the migration. |
| New view or screen | A smoke test in `tests/ui/` that builds it against a migrated connection and a stub page, plus a read-only variant when the screen has write controls. |
| New controller logic (parsing, payment split, audit summaries) | A pure test in `tests/ui/` with no Flet import. |
| Export, backup or archive behaviour | A test in `tests/app/` that reads back the produced file/workbook and asserts its content. |
| Docs, comments, string-only changes | The relevant command from `AGENTS.md` still passes; no new test required. |

Any bug fix gets a test that fails before the fix and passes after it, unless
the fix is in a docs or comment file.

## Running tests

- Whole suite: `uv run pytest`.
- One area: `uv run pytest tests/repositories` (or any file/directory; add
  `-k <pattern>` for a single test).
- The suite is fast and uses only temporary files; there is no fixture to
  reset by hand and no state shared between tests.
- Never point a test at `dev-data/` or the user's real ledger folder: tests
  build their own database through `db_path`.
