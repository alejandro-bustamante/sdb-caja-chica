# Non-functional requirements

> The qualities the system must meet beyond what it does — performance, security,
> compliance, availability and the like — stated as targets and rules the code
> must respect. It does not say how they are achieved (`architecture.md`,
> `code_style.md`) nor how testing works in general (`testing.md`).

## Data integrity & durability

This is the product's reason to exist, so it outranks everything else.

- A committed business record is never lost, silently altered or removed: every
  edit and void leaves the previous state readable (the append-only rules in
  `architecture.md`).
- An operation that touches several tables commits whole or not at all.
- The ledger runs with WAL, `foreign_keys = ON` and `synchronous = FULL`.
- One self-contained copy of the ledger exists for the current day in
  `backups/`, written at startup when today's copy is missing. A failure to
  write it never blocks startup, but it is logged.
- Opening, exporting from or migrating an archived ledger never modifies the
  archived file. Byte-for-byte identity across an open → browse → export → close
  cycle is required and is tested.
- If a target here cannot be met, fix the cause. Trading durability for write
  speed, or adding a stored total for read speed, is not an acceptable trade.

## Performance

The data volume is one small shop for years: thousands of rows on one machine.

- Target: the app opens and the first screen renders in a few seconds on a
  ledger with several years of history, and the balance and "today's list"
  queries answer well under a second.
- The derived queries are SQL over the ledger tables; the audit screen pages 50
  rows at a time so it never renders a whole history at once.
- How to check: time those screens against a copy of a long ledger. If one is
  slow, the query is what gets fixed — adding a cached total or a denormalized
  table to reach the target is disallowed (`architecture.md`, Key constraints).

## Security & privacy

- The app is offline: no socket, no telemetry, no account. A feature that would
  change that revises the Brief first.
- The ledger, its backups and its archives are the owner's data on the owner's
  machine; nothing leaves it and nothing is committed or uploaded by the
  pipeline.
- There is no authentication by design (a name is picked, not a password). The
  user indicator is attribution, not access control, and the UI must not imply
  otherwise.
- Untrusted input is limited to typed text: validated before a write, always
  passed to SQL as bound parameters.
- No credential, token or signing key lives in the repository, the pipelines or
  the packaged app.

## Compatibility

- Delivered target: Windows, as a `flet build windows` executable. Development
  happens on Linux; the code must run on both and the tests must not depend on a
  Windows-only path.
- Python 3.11–3.13 (`requires-python` in `pyproject.toml`).
- The hosted web demo runs inside Pyodide, so a new dependency must be pure
  Python or bundled — a native extension breaks that build.
