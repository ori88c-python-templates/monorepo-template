"""Mark integration and e2e tests. Logging fixtures come from ``shared_log_manager``.

The session MinIO fixture is here so integration and e2e share one container. Unit
tests do not request it, so they do not start MinIO.
"""

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Final, cast

import docker
import pytest
from testcontainers.community.minio import MinioContainer

from tests.minio_store import MinioStore

_TESTS_ROOT: Final = Path(__file__).resolve().parent
_MARKED_TREES: Final = frozenset({"integration", "e2e"})
_OWNED_PREFIXES: Final = (
    "LOGGER__",
    "GITHUB__",
    "GITHUB_ISSUES__",
    "OBJECT_STORAGE__",
    "MONOREPO_ROOT",
)

# The testcontainers default is minio/minio, which Docker Hub and Quay no longer
# publish. Chainguard still ships a MinIO-compatible server.
_MINIO_IMAGE: Final = (
    "cgr.dev/chainguard/minio:latest"
    "@sha256:33c0bd052ced5ed23feb802e08c43dc241129ceeccec4182be87fdfb7cccfcf7"
)


def owned_env_key(key: str) -> bool:
    """Return whether ``key`` is a config variable this suite owns.

    Args:
        key: An environment variable name.

    Returns:
        True when unit and integration tests should drop the key.
    """
    upper = key.upper()
    if upper == "ENV":
        return True
    return upper.startswith(_OWNED_PREFIXES)


@pytest.fixture(autouse=True)
def _clear_owned_env(
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
) -> None:
    """Drop config variables so a developer shell cannot change assertions.

    End-to-end reads the live token from the parent environment, then scrubs
    the child. Clearing here would hide ``GITHUB__TOKEN`` before that read.
    """
    if request.node.get_closest_marker("e2e") is not None:
        return
    environ_keys = list(os.environ)
    for key in environ_keys:
        if owned_env_key(key):
            monkeypatch.delenv(key, raising=False)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark every test under ``integration/`` or ``e2e/`` with that tree's name.

    Args:
        items: The collected session. Tests outside those trees are left unmarked.
    """
    for item in items:
        if not item.path.is_relative_to(_TESTS_ROOT):
            continue
        tree = item.path.relative_to(_TESTS_ROOT).parts[0]
        if tree in _MARKED_TREES:
            item.add_marker(tree)


def _docker_is_available() -> bool:
    """Return whether a Docker daemon answers.

    Returns:
        True when the daemon accepts a ping.
    """
    try:
        docker.from_env().ping()  # pyright: ignore[reportUnknownMemberType]
    except Exception:
        return False
    return True


@pytest.fixture(scope="session")
def minio_store() -> Iterator[MinioStore]:
    """Start MinIO once and publish its endpoint and credentials.

    Yields:
        The endpoint, keys, and the two bucket names. The buckets are not created
        here; each test creates the ones it writes to.

    Skips:
        The session when the Docker daemon is unreachable.
    """
    if not _docker_is_available():
        pytest.skip("Docker is not available")

    container = MinioContainer(image=_MINIO_IMAGE)
    container.with_env("MINIO_ROOT_USER", container.access_key)
    container.with_env("MINIO_ROOT_PASSWORD", container.secret_key)
    container.start()
    try:
        config = cast(
            dict[str, str],
            container.get_config(),  # pyright: ignore[reportUnknownMemberType]
        )
        endpoint = config["endpoint"]
        if "://" not in endpoint:
            endpoint = f"http://{endpoint}"
        yield MinioStore(
            endpoint=endpoint,
            access_key=config["access_key"],
            secret_key=config["secret_key"],
            raw_bucket="github-raw",
            processed_bucket="github-processed",
        )
    finally:
        container.stop()
