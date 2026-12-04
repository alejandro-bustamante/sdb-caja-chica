# Build and obtain the Windows executable

> How the packaged Windows build is produced and how to get it. The pipeline's
> rules and gates are in `guidelines/delivery.md`; this is the procedure.

## What runs

`.github/workflows/ci.yml` has two jobs:

- `test` — on every push and pull request: `uv sync`, `uv run ruff check .`,
  `uv run pytest`.
- `build-windows` — only on a push to `main`, on a `v*` tag, or on a manual run
  from the Actions tab (`workflow_dispatch`), because it downloads the Flutter
  SDK and performs a native build. Concurrent builds are serialised.

The build step is:

```sh
uv run flet build windows --yes --verbose --exclude .venv --exclude dev-data --exclude .git
```

`--yes` accepts the Flutter SDK and build-template downloads; the excludes keep
the virtualenv, the development ledger and git metadata out of the app archive.
The job then zips the payload — `Compress-Archive -Path build/windows/*` — into
`sdb-caja-chica-windows.zip`, because `build/windows` holds the `.exe`, its DLLs
and the `data/` folder.

The build depends on the pins in `pyproject.toml`: `flet` and `flet-cli` on the
same exact version, and the `jni` override for the Dart compile step. Changing
one of them is a build change, not a routine dependency bump.

## Getting the artifact

Two copies are published from each successful build:

- **This run's artifact**, `sdb-caja-chica-windows.zip` (kept 90 days), under the
  run's **Artifacts** section in the Actions tab.
- **A release asset**, downloadable without a GitHub login:
  - builds from `main` (and manual runs) refresh the rolling pre-release
    **Releases → "Windows build (latest)"** (`/releases/tag/windows-latest`), so
    that URL always points at the newest successful build;
  - a `v*` build attaches the same zip to that tag's release.

Extract the zip anywhere and run `sdb_caja_chica.exe` — the filename comes from
`[project].name` in `pyproject.toml`. The ledger is written to the per-user
app-data folder, not next to the executable (see
`docs/dev/reference/configuration.md`).

## Before handing it over

Run the smoke pass from `docs/dev/how-to/manual-qa.md` ("Windows build") against
the extracted executable: pick a user, record a sale, watch the balance move,
confirm the ledger lands in the app-data folder. Automating that in a QEMU VM is
intended but not implemented yet, so this manual pass is the release gate.

## Local build

A local build needs the Flutter SDK and its Windows toolchain installed; the
supported route from this repository is the CI build.
