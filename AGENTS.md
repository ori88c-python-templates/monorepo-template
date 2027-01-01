# Agent instructions

Read the rule before the work it names. The rule file is the source of truth; this page only points at it.

## Root rules

- Before any change, read [invariants](.cursor/rules/invariants.mdc).
- Before adding or changing configuration, read [configuration](.cursor/rules/config.mdc).
- Before adding a logger or a log call, read [logging](.cursor/rules/logging.mdc).
- Before adding, changing, or reviewing tests, read [tests](.cursor/rules/tests.mdc).
- Before adding or renaming a module, read [file naming](.cursor/rules/file-naming.mdc).
- Before naming a local, writing a loop, a condition, or a lookup, or replacing a comment with a name, read [local code](.cursor/rules/local-code.mdc).
- Before adding a module, class, or function, read [docstrings](.cursor/rules/docstrings.mdc).
- Before adding a module constant or an instance attribute, read [Final](.cursor/rules/final.mdc).
- Before adding or changing validation, read [validation](.cursor/rules/validation.mdc).
- Before changing a `[project].version` or a dependency specifier under `python/`, read [lockfile](.cursor/rules/lockfile.mdc).
- Before creating a commit, read [commits](.cursor/rules/commits.mdc).

## FastAPI blueprint

Category rules live under [`python/_templates/fastapi/.cursor/rules/`](python/_templates/fastapi/.cursor/rules/).

- Before any FastAPI change, read [architecture](python/_templates/fastapi/.cursor/rules/architecture.mdc).
- Before adding a logger or a log call in a FastAPI app, read [logging](python/_templates/fastapi/.cursor/rules/logging.mdc).
- Before adding, changing, or reviewing FastAPI tests, read [tests](python/_templates/fastapi/.cursor/rules/tests.mdc).
- Before adding or changing a Prometheus series, read [metrics](python/_templates/fastapi/.cursor/rules/metrics.mdc).
- Before registering middleware or the metrics router, read [middleware order](python/_templates/fastapi/.cursor/rules/middleware-order.mdc).
- Before changing OpenAPI copy, read [Swagger](python/_templates/fastapi/.cursor/rules/swagger.mdc).
- Before adding authentication, read [authentication](python/_templates/fastapi/.cursor/rules/auth.mdc).

## FastMCP blueprint

Category rules live under [`python/_templates/fastmcp/.cursor/rules/`](python/_templates/fastmcp/.cursor/rules/).

- Before any FastMCP change, read [architecture](python/_templates/fastmcp/.cursor/rules/architecture.mdc).
- Before adding a logger or a log call in a FastMCP app, read [logging](python/_templates/fastmcp/.cursor/rules/logging.mdc).
- Before adding, changing, or reviewing FastMCP tests, read [tests](python/_templates/fastmcp/.cursor/rules/tests.mdc).
- Before adding or changing a Prometheus series, read [metrics](python/_templates/fastmcp/.cursor/rules/metrics.mdc).
- Before registering middleware or the metrics router, read [middleware order](python/_templates/fastmcp/.cursor/rules/middleware-order.mdc).
- Before registering an HTTP route or an MCP primitive, read [registrator functions](python/_templates/fastmcp/.cursor/rules/registrator-funcs.mdc).
- Before setting a custom-route name or MCP catalog copy, read [HTTP route schema](python/_templates/fastmcp/.cursor/rules/swagger.mdc).
- Before adding authentication, read [authentication](python/_templates/fastmcp/.cursor/rules/auth.mdc).

## Task-runner blueprint

Category rules live under [`python/_templates/task_runner/.cursor/rules/`](python/_templates/task_runner/.cursor/rules/).

- Before any task-runner change, read [architecture](python/_templates/task_runner/.cursor/rules/architecture.mdc).
- Before adding a logger or a log call in a task runner, read [logging](python/_templates/task_runner/.cursor/rules/logging.mdc).
- Before adding, changing, or reviewing task-runner tests, read [tests](python/_templates/task_runner/.cursor/rules/tests.mdc).
- Before adding or changing task-runner configuration, read [configuration](python/_templates/task_runner/.cursor/rules/config.mdc).

## Airflow DAG blueprint

Category rules live under [`python/_templates/airflow_dag/.cursor/rules/`](python/_templates/airflow_dag/.cursor/rules/).

- Before any Airflow DAG change, read [architecture](python/_templates/airflow_dag/.cursor/rules/architecture.mdc).
- Before adding a logger or a log call in an Airflow DAG app, read [logging](python/_templates/airflow_dag/.cursor/rules/logging.mdc).
- Before adding, changing, or reviewing Airflow DAG tests, read [tests](python/_templates/airflow_dag/.cursor/rules/tests.mdc).
- Before adding or changing Airflow DAG configuration, read [configuration](python/_templates/airflow_dag/.cursor/rules/config.mdc).
- Before adding or changing a DAG module or a task body, read [DAGs and tasks](python/_templates/airflow_dag/.cursor/rules/dags.mdc).
- Before changing the Airflow image, read [images](python/_templates/airflow_dag/.cursor/rules/images.mdc).

## Skills

- Before adding, renaming, or deleting an app or a shared package, read [scaffold scripts](.cursor/skills/scaffold-scripts/SKILL.md).
- Before adding or changing a logical database, its Alembic history, or its Compose migrate service, read [Alembic](.cursor/skills/alembic/SKILL.md).
- Before adding a client, adapter, or service, or moving one between an app and `python/packages/`, read [client packages](.cursor/skills/client-packages/SKILL.md).
- Before adding another app category, read [add app category](.cursor/skills/add-app-category/SKILL.md).
