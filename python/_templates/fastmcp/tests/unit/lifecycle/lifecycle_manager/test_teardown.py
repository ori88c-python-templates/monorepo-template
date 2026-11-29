"""A failed close is logged and does not skip the remaining resources."""

import asyncio
from io import BytesIO
from typing import cast
from unittest.mock import AsyncMock

from prometheus_client import CollectorRegistry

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
from shared_log_manager.testing import read_records
from shared_redis import RedisClient
from tests.unit.app_state_factory import AppStateFactory

_STOP_FAILED = "lifecycle.resource.stop_failed"
_TASK_NAME = "event-loop-lag"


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


async def test_failed_redis_stop_is_logged_and_the_probe_still_stops(
    sink: BytesIO,
    make_app_state: AppStateFactory,
    redis_client: AsyncMock,
) -> None:
    """Redis ``stop`` raising does not leave the lag probe running.

    The failure is a ``lifecycle.resource.stop_failed`` record on the manager's
    stream, and teardown itself does not raise.

    Args:
        sink: Buffer the manager writes the failure record to.
        make_app_state: Factory that attaches the shared Redis double.
        redis_client: Redis double whose ``stop`` raises.
    """
    redis_client.stop.side_effect = RuntimeError("boom")
    state = make_app_state(redis=cast(RedisClient, redis_client))
    lifecycle = LifecycleManager(
        _dev_config(),
        logger_stream=sink,
        prometheus_collector_registry=CollectorRegistry(),
    )
    lifecycle._event_loop_lag.start()  # pyright: ignore[reportPrivateUsage]

    await lifecycle._teardown_by_reverse_topological_order(state)  # pyright: ignore[reportPrivateUsage]

    running = {task.get_name() for task in asyncio.all_tasks()}
    assert _TASK_NAME not in running
    failed = [record for record in read_records(sink) if record["msg"] == _STOP_FAILED]
    assert len(failed) == 1
    assert failed[0]["resource"] == "redis"
    assert "RuntimeError: boom" in failed[0]["exception"]
