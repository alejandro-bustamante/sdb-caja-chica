# Delivery

> How code gets from a commit to running software: continuous integration,
> deployment, environments, versioning and releases. It states the pipeline's
> intent and rules — not its configuration (link to it), not the build and test
> commands (`AGENTS.md`) and not the test strategy (`testing.md`). It exists only
> if a pipeline builds or deploys the project.

## Continuous integration

`.github/workflows/ci.yml` runs on every push and pull request, on a
`windows-latest` runner:

1. `uv sync`
2. `uv run ruff check .`
3. `uv run pytest`

All three must pass; a red run is fixed, never silenced, and the build never
substitutes for the tests.

## Environments

| Environment | What it is | What it is for |
|---|---|---|
| Local (Linux) | The developer machine; ledger under `dev-data/` (git-ignored). | Development and the manual QA pass. |
| CI (`windows-latest`) | A clean Windows runner. | Lint, tests and the packaged Windows build. Never user data. |
| The shop's Windows machine | The delivered executable, ledger in the user's local app-data folder. | Real business use; the only environment with real data. |
| GitHub Pages | A static Pyodide build with an in-memory, demo-seeded ledger. | Showing the app. Nothing persists between page loads. |

The web demo is not a deployment of the product: it has no durability and is not
supported as one.

## Deployment

- **Windows executable:** the `build-windows` job runs only on a push to
  `main`, on a `v*` tag, or on a manual run, because `flet build windows`
  downloads the Flutter SDK and performs a full native build — too slow for
  every commit. It zips `build/windows` and publishes the zip both as the run's
  artifact (90 days) and as a release asset: the rolling `windows-latest`
  pre-release for builds from `main` or a manual run, the tag's own release for
  a `v*` build. Delivery is manual: whoever releases downloads the zip, extracts
  it and runs the `.exe`. There is no installer and no auto-update.
- **Packaging versions are pinned.** `flet` and `flet-cli` in `pyproject.toml`
  must stay on the same exact version: the build bundles the app's dependencies
  with the CLI's template, so a floating range ships a Flet newer than the code
  targets. The `jni` override there exists for the same reason.
- **Web demo:** `.github/workflows/pages.yml` runs `flet publish` on every push
  to `main` (and on manual dispatch) and deploys the static `dist/` to GitHub
  Pages.
- **Before the first release to the shop:** boot the downloaded `.exe` on a
  Windows machine and smoke-test it — pick a user, record a sale, watch the
  balance move, confirm the ledger lands in the app-data folder. Automating that
  in a minimal QEMU VM is intended and deferred; until it exists the manual pass
  is the release gate.
- **Rollback:** re-run CI on the previous good commit and hand out that artifact.
  A ledger file is never rolled back — the app is append-only, and an older
  build opening a newer *archived* file is refused rather than migrated down.

## Versioning & releases

- The version lives in `pyproject.toml` (`[project].version`). A release is a
  `v*` tag, which is what triggers the packaging job; there is no changelog file
  — the commit history is the record.
- `main` is the branch CI packages, so it is kept releasable.
- The ledger schema has its own version, tracked in `schema_version`, independent
  of the app version: an upgrade migrates an open ledger forward.

## Secrets & permissions

- The pipeline holds no secrets: only the repository's default `GITHUB_TOKEN`,
  plus the `pages`/`id-token` permissions the Pages job declares.
- Deploying is done by whoever can push to `main` or push a tag; a tag is the
  explicit release decision.
- Nothing in the repository may contain a credential, a signing key or a database
  file. Rules for secrets in code are in `code_style.md`.
