---
name: add-app-category
description: >-
  Add another app category to the monorepo: a new blueprint under
  python/_templates and the scaffold_scripts edits that teach add_app.py
  about it. Use when the user asks for a new app kind, a new template
  category, a worker or CLI or gRPC blueprint, or a new [tool.monorepo] type.
---

# Add an app category

A category is a blueprint directory under `python/_templates/<category>` plus the places in `scaffold_scripts/` that name it. CI discovers apps by directory and blueprints by `python/_templates/*/pyproject.toml`, so no workflow changes.

Start from the closest existing blueprint. `fastapi` for an HTTP server with a database, `fastmcp` for an HTTP server without one, `task_runner` for a process that runs once and exits, `airflow_dag` for a DAG whose tasks each have their own composition root.

## The blueprint

`add_app.py` copies the directory, then rewrites it. These are the parts it reads, so they must be present:

- The import package is `src/app`. The installed copy is renamed to the app name. Imports inside the tree are `from app.…` and `import app`.
- `src/app/config/app_consts.py` has `APP_NAME: Final = "<proof_name>"`. That proof name is the identity the blueprint speaks as (`^[a-z][a-z0-9_]*$`). Every occurrence of it and its hyphenated form is replaced on install. Pick a name that does not collide with a real word in the tree.
- `.env.example` holds that category's app-specific settings, without an app-name prefix. An HTTP category includes `SERVER__PORT`.
- `src/app/lifecycle/process_identity.py` holds that category's `ProcessIdentity` subclass. The ABC in `shared_log_manager` stamps `env`, `instance`, and `app.version`. The subclass adds the extra keys that category logs, such as `app`, or `dag_id` and `airflow_task`. `LifecycleManager` builds that subclass and passes it to `LogManager`.
- `pyproject.toml` has `[tool.monorepo] type = "<category>"`, `[tool.uv.build-backend] module-name = "app"`, and shared packages as `{ path = "../../packages/<dir>" }` sources. Install turns those into `{ workspace = true }`. A process with `main.py` also has `[project.scripts]` with one entry `app = "app.main:main"`. An Airflow DAG blueprint has neither `main.py` nor `[project.scripts]`.
- `[tool.importlinter]` has `root_package = "app"`, one `layers` contract with `exhaustive = true` and `containers = ["app"]` that names every top-level package under `src/app`. HTTP and task-runner blueprints keep the framework out of `app.services` and `app.config`. An Airflow DAG blueprint uses `Only DAG modules import Airflow`, with sources `lifecycle`, `task_runner`, `state`, `services`, `config`, and `models`. It also forbids DAG modules from reaching below the task factories, and keeps each DAG's task lifecycle, runner, state, and config modules independent. Install rewrites `app` to the new import name. Shared packages have no contract.
- `README.md` contains a line that starts with `Shared packages supply`. Install replaces everything above it with the app's own opening.
- `Dockerfile` builds from `python/` with `COPY packages ./packages` and `COPY apps ./apps`, and ends in `CMD ["<proof-distribution>"]`. An HTTP category has `EXPOSE <port>`; install reads that port as the proof port. A category without a server has no `EXPOSE` line. An Airflow DAG image keeps `CMD ["python", "-m", "airflow.sdk.execution_time.execute_workload"]`; install rewrites `--package` and leaves that `CMD` alone.
- `.cursor/rules/` holds only what this category does differently from the root rules.
- `tests/unit` always. `tests/integration` and `tests/e2e` only when they hold tests, because CI runs one job per existing directory.

Do not add `LICENSE`, `.dockerignore`, `.pre-commit-config.yaml`, or `.gitignore` to the blueprint. The repository root owns those.

## The scripts

- `scaffold_scripts/helpers/names.py`: add the constant, add it to `CATEGORIES`, extend the `_CATEGORY` regex, and update the `require_category` message. When the category has no server port, add it to `NO_PORT_CATEGORIES` so `_proof_identity` returns `port=None`.
- `scaffold_scripts/add_app.py`: add the category to the argparse `choices` and the description.
- `scaffold_scripts/helpers/copy_template.py`: add the display name to `_LABEL_BY_CATEGORY`. Skip the Dockerfile `CMD` rewrite when the image command is a workload module rather than the distribution name. Today that skip is `category != AIRFLOW_DAG`; a later workload category must widen the check. Skip the `[project.scripts]` rewrite when the blueprint has no `[project.scripts]`.
- `scaffold_scripts/helpers/operations.py`: port assignment is already a membership test on `NO_PORT_CATEGORIES`. A new HTTP category needs no edit there.
- `scaffold_scripts/helpers/env_example.py`: HTTP install writes the assigned `SERVER__PORT` into the copied app `.env.example`. A new category that has no server port does not need a change here.
- Tests: one add, rename, and delete round trip in `scaffold_scripts/tests/test_commands.py`, and the port rewrite in `test_env_example.py`.

Then list the category in the Commands and Ports sections of `.cursor/skills/scaffold-scripts/SKILL.md` and in the root `README.md`.

## Verify

From `python/`, add one app, run its checks, and delete it:

```text
uv run python ../scaffold_scripts/add_app.py <category> smoke_<category>
uv run ruff check apps/smoke_<category>
uv run pyright apps/smoke_<category>
uv run lint-imports --config apps/smoke_<category>/pyproject.toml
uv run --directory apps/smoke_<category> pytest
uv run python ../scaffold_scripts/delete_app.py smoke_<category>
```

The Blueprints workflow runs the same scaffold-and-checks steps for every category on each change under `python/_templates`, `python/packages`, or `scaffold_scripts`. Each existing suite of the scaffolded app (`unit`, `integration`, `e2e`) is its own job. Locally, `uv run --directory apps/smoke_<category> pytest` still runs every suite.
