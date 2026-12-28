# Task runner template

Blueprint for a task runner in this monorepo. It is not a uv workspace member.
It speaks as the proof app `github_report`; `scaffold_scripts/add_app.py task_runner <name>`
copies it into `python/apps/<name>` and rewrites that identity to yours.

Shared packages supply config, logging, the installed version, and the GitHub client.
This tree keeps `CsvReportWriter`, `TaskRunner`, and `LifecycleManager`.
The run writes a CSV and exits. It does not listen on a port.

## Run

The commands below use the proof name. In an installed app they read as that app's name.
From `python/`, after `uv sync --all-packages --all-groups`:

```text
uv run --directory apps/github_report github-report
uv run --directory apps/github_report pytest
```

After install, settings come from the repo-root `.env` and `python/apps/<name>/.env`.
This app reads `GITHUB__*` and `GITHUB_REPORT__OUTPUT_DIR_PATH`. It has no server
port. Copy `.env.example` to `.env` in the installed app directory.

The image builds from the `python/` directory:

```text
docker build -f apps/github_report/Dockerfile .
```

`MONOREPO_ROOT=/app` lets the process discover `/app/.env` and `/app/apps/<name>/.env` when those files exist. Compose still injects values through `env_file`.
`docker compose up` does not start this app. Run it on its own:

```text
docker compose --profile github-report run --build --rm github-report
```
