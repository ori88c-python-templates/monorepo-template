# task_runner

The orchestrator of one run. `run()` is what `main` awaits after the composition root has
started the clients.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Why a layer of its own](#why-a-layer-of-its-own)

## Belongs here

- `task_runner.py`, exporting `TaskRunner`. The constructor takes `AppServices`,
  `GithubSearchConfig`, and a child logger. Callers import
  `from app.task_runner import TaskRunner`.
- The order of the workflow: fetch the popular repositories, then write the CSV.

`run()` logs `task_runner.run.started`, awaits `github_adapter.get_popular_repos`, awaits
`csv_report_writer.write`, then logs `task_runner.run.completed` with the repository count.

## Does not belong here

- The work of a step. Data transformation, validation, retries, loops over records, and I/O
  belong in a service, where they are unit-tested on their own. If `run()` grows branches, a
  service is missing.
- Clients. The runner receives `AppServices` and `GithubSearchConfig`. It cannot reach past a
  service to a client.
- Constructing anything. `lifecycle/` builds the services and this runner.

## Why a layer of its own

The runner takes `AppServices` from [`state/`](../state/README.md), so it has to sit above
that package and cannot live in `services/`. Sitting directly below `lifecycle/` also makes
the split structural: `uv run lint-imports` fails if a service imports the runner, so
services stay independent steps the orchestrator composes.
