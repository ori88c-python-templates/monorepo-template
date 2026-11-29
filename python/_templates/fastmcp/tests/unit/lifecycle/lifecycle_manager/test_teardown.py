"""A failed close is logged and does not skip the rest of shutdown."""

from io import BytesIO
from typing import cast
from unittest.mock import AsyncMock

from app.config import AppConfig
from app.lifecycle import LifecycleManager
from shared_config import (
    Environment,
    LoggerConfig,
    McpConfig,
    PrometheusConfig,
    RedisConfig,
    ServerConfig,
)
from shared_log_manager.testing import ManagerFactory, read_records
from shared_redis import RedisClient
from tests.unit.app_state_factory import build_app_state

_STOP_FAILED = "lifecycle.resource.stop_failed"


class _FlushRecordingStream(BytesIO):
    """Buffer that records whether shutdown flushed it."""

    def __init__(self) -> None:
        """Start empty, with flush not yet observed."""
        super().__init__()
        self.flushed = False

    def flush(self) -> None:
        """Record that shutdown reached the log flush, then flush the buffer."""
        self.flushed = True
        super().flush()


def _dev_config() -> AppConfig:
    """Return settings that construct a manager without reading ``.env``.

    Returns:
        A development configuration pointed at loopback. Nothing connects.
    """
    return AppConfig(
        ENV=Environment.DEV,
        server=ServerConfig(PORT=8081),
        logger=LoggerConfig(),
        redis=RedisConfig(HOST="127.0.0.1"),
        mcp=McpConfig(),
        prometheus=PrometheusConfig(),
    )


async def test_failed_redis_stop_is_logged_and_shutdown_continues(
    make_manager: ManagerFactory,
    redis_client: AsyncMock,
) -> None:
    """Redis ``stop`` raising is logged, and the log manager is still flushed.

    Teardown itself does not raise. The failure record names the resource and
    carries the traceback.

    Args:
        make_manager: Builds the state's manager on the recording stream.
        redis_client: Redis double whose ``stop`` raises.
    """
    sink = _FlushRecordingStream()
    redis_client.stop.side_effect = RuntimeError("boom")
    state = build_app_state(make_manager(stream=sink), redis=cast(RedisClient, redis_client))
    lifecycle = LifecycleManager(_dev_config(), stream=sink)

    await lifecycle._teardown_by_reverse_topological_order(state)  # pyright: ignore[reportPrivateUsage]

    failed = [record for record in read_records(sink) if record["msg"] == _STOP_FAILED]
    assert len(failed) == 1
    assert failed[0]["resource"] == "redis"
    assert "RuntimeError: boom" in failed[0]["exception"]
    assert sink.flushed
