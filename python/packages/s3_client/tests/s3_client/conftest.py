"""MinIO fixture for the S3 integration test."""

from collections.abc import Iterator
from typing import Final, cast

import docker
import pytest
from minio_store import MinioStore
from testcontainers.community.minio import MinioContainer

# The testcontainers default is minio/minio, which Docker Hub and Quay no longer
# publish. Chainguard still ships a MinIO-compatible server.
_MINIO_IMAGE: Final = (
    "cgr.dev/chainguard/minio:latest"
    "@sha256:33c0bd052ced5ed23feb802e08c43dc241129ceeccec4182be87fdfb7cccfcf7"
)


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
        The endpoint and keys. The bucket is not created here.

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
        )
    finally:
        container.stop()
