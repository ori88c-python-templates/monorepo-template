"""Function-scoped resources for the GitHub-issues DAG test."""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Final, NamedTuple
from uuid import uuid4

import pytest
from pydantic import HttpUrl, SecretStr

from app.config.object_storage_buckets_config import ObjectStorageBucketsConfig
from s3_client import S3Client
from shared_config import ObjectStorageConfig
from shared_log_manager import LogManager
from tests.e2e.dags.github_issues_dag.dag_test_process import DagTestWorkspace
from tests.minio_store import MinioStore

_OVERRIDE_NAMES: Final = frozenset(
    {
        "ENV",
        "DAG_RUN_ID",
        "GITHUB",
        "GITHUB_ISSUES",
        "LOGGER",
        "OBJECT_STORAGE",
        "PYTHON_OPERATORS_VIRTUAL_ENV_MODE",
    }
)
_OVERRIDE_PREFIXES: Final = (
    "AIRFLOW_",
    "_AIRFLOW_",
    "GITHUB__",
    "GITHUB_ISSUES__",
    "LOGGER__",
    "OBJECT_STORAGE__",
)
_DAG_SHIM: Final = """\
from airflow.sdk import DAG as DAG

from app.dags.github_issues_dag import github_issues_dag as github_issues_dag
"""
_PINNED_REPO_URL: Final = "https://github.com/pallets/flask"
_PINNED_MAX_ISSUES: Final = "180"


class E2eStorage(NamedTuple):
    """Connection settings and the unique buckets this DAG run will create.

    Attributes:
        connection: MinIO endpoint and credentials.
        buckets: Raw and processed bucket names reserved for this test.
    """

    connection: ObjectStorageConfig
    buckets: ObjectStorageBucketsConfig


@pytest.fixture
def e2e_storage(minio_store: MinioStore) -> E2eStorage:
    """Reserve unique names on session MinIO; the DAG creates both buckets."""
    suffix = uuid4().hex
    return E2eStorage(
        connection=ObjectStorageConfig(
            ENDPOINT_URL=HttpUrl(minio_store.endpoint),
            ACCESS_KEY_ID=SecretStr(minio_store.access_key),
            SECRET_ACCESS_KEY=SecretStr(minio_store.secret_key),
            USE_PATH_STYLE=True,
        ),
        buckets=ObjectStorageBucketsConfig(
            RAW_BUCKET=f"e2e-raw-{suffix}",
            PROCESSED_BUCKET=f"e2e-processed-{suffix}",
        ),
    )


@pytest.fixture
def s3_reader(e2e_storage: E2eStorage, log_manager: LogManager) -> Iterator[S3Client]:
    """Yield a started MinIO client for reading the DAG's output."""
    client = S3Client(e2e_storage.connection, log_manager.get_child_logger("S3Client"))
    try:
        client.start()
        yield client
    finally:
        client.stop()


@pytest.fixture
def airflow_workspace(tmp_path: Path, e2e_storage: E2eStorage) -> DagTestWorkspace:
    """Prepare a fresh Airflow home and pass settings only to the child process."""
    airflow_home = tmp_path / "airflow"
    dags_dir = airflow_home / "dags"
    dags_dir.mkdir(parents=True)
    # DAG.test serializes the DAG through the local bundle before creating its run.
    # The explicit Airflow import lets safe-mode discovery find the shim.
    (dags_dir / "github_issues_dag.py").write_text(_DAG_SHIM, encoding="utf-8")

    return DagTestWorkspace(
        working_dir=tmp_path,
        environment=_child_environment(airflow_home, dags_dir, e2e_storage),
    )


def _child_environment(
    airflow_home: Path,
    dags_dir: Path,
    storage: E2eStorage,
) -> dict[str, str]:
    """Preserve OS and network settings but replace inherited workflow configuration."""
    env: dict[str, str] = {}
    for key, value in os.environ.items():
        upper_key = key.upper()
        is_owned_name = upper_key in _OVERRIDE_NAMES
        has_owned_prefix = upper_key.startswith(_OVERRIDE_PREFIXES)
        should_drop = is_owned_name or has_owned_prefix
        if not should_drop:
            env[key] = value
    db_path = airflow_home / "airflow.db"
    env.update(
        {
            "AIRFLOW_HOME": str(airflow_home),
            "AIRFLOW__CORE__DAGS_FOLDER": str(dags_dir),
            "AIRFLOW__CORE__LOAD_EXAMPLES": "false",
            "AIRFLOW__DATABASE__SQL_ALCHEMY_CONN": f"sqlite:///{db_path.as_posix()}",
            # Airflow's synchronous shutdown cannot close pooled aiosqlite connections.
            "AIRFLOW__DATABASE__SQL_ALCHEMY_POOL_ENABLED": "false",
            "OBJECT_STORAGE__ENDPOINT_URL": str(storage.connection.ENDPOINT_URL),
            "OBJECT_STORAGE__ACCESS_KEY_ID": storage.connection.ACCESS_KEY_ID.get_secret_value(),
            "OBJECT_STORAGE__SECRET_ACCESS_KEY": (
                storage.connection.SECRET_ACCESS_KEY.get_secret_value()
            ),
            "OBJECT_STORAGE__REGION": storage.connection.REGION,
            "OBJECT_STORAGE__USE_PATH_STYLE": str(storage.connection.USE_PATH_STYLE).lower(),
            "OBJECT_STORAGE__RAW_BUCKET": storage.buckets.RAW_BUCKET,
            "OBJECT_STORAGE__PROCESSED_BUCKET": storage.buckets.PROCESSED_BUCKET,
            "GITHUB__REPO_URL": _PINNED_REPO_URL,
            "GITHUB__MAX_ISSUES": _PINNED_MAX_ISSUES,
            "GITHUB_ISSUES__TEMP_DIR": str(airflow_home.parent / "work"),
        }
    )
    token = _inherited_token()
    if token is not None:
        env["GITHUB__TOKEN"] = token
    return env


def _inherited_token() -> str | None:
    """Return the parent process token, when one is set.

    Actions supplies ``GITHUB_TOKEN``. A local run may already have ``GITHUB__TOKEN``.

    Returns:
        The token value, or ``None`` when the run should stay unauthenticated.
    """
    for key, value in os.environ.items():
        upper = key.upper()
        is_token_key = upper in {"GITHUB__TOKEN", "GITHUB_TOKEN"}
        has_token = is_token_key and bool(value)
        if has_token:
            return value
    return None
