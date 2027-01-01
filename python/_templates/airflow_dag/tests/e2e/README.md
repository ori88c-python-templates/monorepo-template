# e2e

One happy-path `DAG.test()` of the demo DAG against live GitHub and the session MinIO.

## Table of Contents

- [Belongs here](#belongs-here)
- [Does not belong here](#does-not-belong-here)
- [Running](#running)

## Belongs here

The [happy-path test](dags/github_issues_dag/test_happy_path.py) explicitly runs the DAG
and checks for a successful DagRun and two CSVs at the expected MinIO keys, each with
its expected header and at least one data row. Retries, empty listings, and bucket errors
stay in unit and integration.

[Function-scoped fixtures](dags/github_issues_dag/conftest.py) prepare a temporary
Airflow home and SQLite DB location, reserve fresh bucket names for the DAG to create,
and own the S3 reader. The test runs `DAG.test(use_executor=False)` in a child Python
process, where the tasks and XCom run through Airflow without changing pytest's
environment, working directory, or logging. The child drops inherited `_AIRFLOW_*`,
`AIRFLOW_*`, `GITHUB__*`, `GITHUB_ISSUES__*`, `OBJECT_STORAGE__*`, and `LOGGER__*`
prefixes, and the exact names `ENV`, `DAG_RUN_ID`, `GITHUB`, `GITHUB_ISSUES`,
`LOGGER`, `OBJECT_STORAGE`, and `PYTHON_OPERATORS_VIRTUAL_ENV_MODE`, then pins
MinIO, the buckets, `GITHUB__REPO_URL`, `GITHUB__MAX_ISSUES`, and the temp
directory. Task loaders still discover the root and app `.env` files. Process
environment wins for the keys the child sets. An unpinned key such as
`GITHUB__MAX_PAGES` can still come from those files. The child pins 180 issues
from `pallets/flask`, and it forwards `GITHUB__TOKEN` when one is set. Actions
`GITHUB_TOKEN` is mapped onto that key. The result, log, and both downloaded
reports are separate files in the test's temporary directory.

The root [`../conftest.py`](../conftest.py) marks every test collected under this tree as
`e2e` and owns the session MinIO fixture shared with integration.

## Does not belong here

A client or one task factory against MinIO belongs in
[`../integration/`](../integration/README.md). In-process tests (buffers, temp files,
`AsyncMock`) belong in [`../unit/`](../unit/README.md).

## Running

The Blueprints workflow scaffolds this category and runs `pytest tests/e2e`, passing the
Actions token to pytest. Native Windows skips the module because `DAG.test()` loads
Airflow's DAG-bundle module, which imports `fcntl`. On Windows, run the same suite
from Linux or from this container, from the repository root:

```text
docker run --rm -v "${PWD}:/src:ro" -v /var/run/docker.sock:/var/run/docker.sock -e TESTCONTAINERS_HOST_OVERRIDE=host.docker.internal --add-host=host.docker.internal:host-gateway python:3.14-bookworm bash -lc 'apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && curl -LsSf https://astral.sh/uv/0.13.7/install.sh | sh && export PATH=/root/.local/bin:$PATH && cp -a /src /work && cd /work/python && uv sync --frozen --all-packages --all-groups && uv run python ../scaffold_scripts/add_app.py airflow_dag smoke_airflow_dag && uv run --directory apps/smoke_airflow_dag pytest tests/e2e -v --tb=short'
```

The copy keeps the working tree unchanged. Pass `-e GITHUB_TOKEN` when a token is
available. The suite reports `1 passed`; a skip is a failure of that run.
