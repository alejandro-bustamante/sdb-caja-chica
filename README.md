# Small Shop Sales Ledger

This project's brief — what it is and who it's for, its scope, non-goals and
success criteria — lives in [`AGENTS.md`](AGENTS.md). It is kept in one place
only; this file does not mirror it.

## Getting started

Requires Python 3.11–3.13 and [`uv`](https://docs.astral.sh/uv/). The app is
developed on Linux and delivered as a Windows executable.

```sh
uv sync
uv run python -m app.main
```

The first launch asks which user is working; a brand-new ledger then asks once
for the cash already in the drawer, so the balance starts correct.

The ledger is one SQLite file named `ledger.db`. A packaged executable stores it
in the per-user application-data folder (`%LOCALAPPDATA%\SDB Caja Chica\` on
Windows, `$XDG_DATA_HOME/SDB Caja Chica/` or `~/.local/share/SDB Caja Chica/`
elsewhere), with a rolling daily backup under `backups/` next to it. Running
from source without an override uses `./dev-data/` instead, so development never
touches real data. Set `SDB_CAJA_CHICA_DATA_DIR` to point at a different folder.
Details: `docs/dev/reference/configuration.md`.

## Commands

- Build (Windows executable): `uv run flet build windows`
- Build (web demo): `uv run flet publish --base-url /sdb-caja-chica/ --route-url-strategy hash`
- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Run: `uv run python -m app.main`

The Windows build downloads the Flutter SDK and performs a full native build, so
it runs in CI (or from the Actions tab) rather than locally;
`docs/dev/how-to/build-windows-executable.md` explains how to download the
result.

## Agents and contributors

- Start with [`AGENTS.md`](AGENTS.md); it points to the workflow and everything
  else.
- Documentation lives under `docs/`, organized as described in
  [`guidelines/documentation.md`](guidelines/documentation.md).
- The manual QA pass before shipping a change is in
  `docs/dev/how-to/manual-qa.md`.
