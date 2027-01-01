# Airflow DAG template

Blueprint for an Airflow DAG app in this monorepo. It is not a uv workspace member.
It speaks as the proof app `github_issues`; `scaffold_scripts/add_app.py airflow_dag <name>`
copies it into `python/apps/<name>` and rewrites that identity to yours.

Shared packages supply config, logging, the installed version, and the GitHub, S3, and
DuckDB clients. This tree keeps the demo DAG, per-task config, state, lifecycle, runners,
and services. Each task has its own composition root. The app has no server port and no
`main.py`.

The demo DAG creates the raw and processed buckets, fetches issues from `GITHUB__REPO_URL`,
and writes daily statistics. Each task has its own config, state, lifecycle factory, and
runner. Each task loads its own layered env files: the repo-root `.env`, then this app's
`.env`, then the process environment.

## Run

The commands below use the proof name. In an installed app they read as that app's name.
From `python/`, after `uv sync --all-packages --all-groups`:

```text
uv run --directory apps/github_issues pytest
```

After install, settings come from the repo-root `.env` and `python/apps/<name>/.env`.
This app reads `GITHUB__*`, `OBJECT_STORAGE__RAW_BUCKET`, `OBJECT_STORAGE__PROCESSED_BUCKET`,
and `GITHUB_ISSUES__TEMP_DIR`. Fetch and aggregate delete everything in
`GITHUB_ISSUES__TEMP_DIR`, so concurrent task instances need isolated directories.
Connection keys for MinIO live in the root file.
Copy `.env.example` to `.env` in the installed app directory.

The image builds from the `python/` directory:

```text
docker build -f apps/github_issues/Dockerfile .
```

The image `CMD` is the Airflow workload module, not the distribution name.
`MONOREPO_ROOT=/app` lets the process discover `/app/.env` and `/app/apps/<name>/.env`
when those files exist. Compose still injects values through `env_file`.
`docker compose up` does not start this app.
Airflow's executor supplies the workload payload. A bare run of the image exits 2.

The DAG must be discoverable by the DAG processor, and the package must be installed
in the task runtime.

## Tests

Unit tests are offline. Integration talks to MinIO in Testcontainers. E2e runs
`DAG.test()` against live GitHub and MinIO, and skips on native Windows because
`DAG.test()` loads Airflow's DAG-bundle module, which imports `fcntl`.
