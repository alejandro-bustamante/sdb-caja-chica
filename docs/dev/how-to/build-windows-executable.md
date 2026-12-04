# Build and obtain the Windows executable

> How the packaged Windows build is produced and how to get it. The pipeline's
> rules and gates are in `guidelines/delivery.md`; this is the procedure.

## What runs

`.github/workflows/ci.yml` has two jobs:

- `test` — runs on every push and pull request: `uv sync`, `uv run ruff check .`,
  `uv run pytest`.
- `build-windows` — runs only on a push to `main` or on a `v*` tag, because it
  downloads the Flutter SDK and performs a native build.

The build step is:

```sh
uv run flet build windows --yes --verbose --exclude .venv --exclude dev-data --exclude .git
```

`--yes` accepts the Flutter SDK and build-template downloads; the excludes keep
the virtualenv, the development ledger and git metadata out of the app archive.
The output under `build/windows` is uploaded as the artifact
`sdb-caja-chica-windows` (kept 30 days).

## Getting the artifact

1. Open the repository's **Actions** tab and pick the most recent `CI` run on
   `main` (or on the tag you want).
2. Under **Artifacts**, download `sdb-caja-chica-windows`.
3. Extract it anywhere and run `sdb_caja_chica.exe` — the filename comes from
   `[project].name` in `pyproject.toml`.

The ledger is written to the per-user app-data folder, not next to the
executable (see `docs/dev/reference/configuration.md`).

## Before handing it over

Run the smoke pass from `docs/dev/how-to/manual-qa.md` ("Windows build") against
the extracted executable: pick a user, record a sale, watch the balance move,
confirm the ledger lands in the app-data folder. Automating that in a QEMU VM is
intended but not implemented yet, so this manual pass is the release gate.

## Local build

A local build needs the Flutter SDK and its Windows toolchain installed; the
supported route from this repository is the CI artifact.
