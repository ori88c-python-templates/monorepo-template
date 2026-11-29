"""The lag histogram is served from the same registry as the HTTP series."""

from httpx import ASGITransport, AsyncClient
from prometheus_client import CollectorRegistry
from samples import METRIC_NAME

from helpers import instrumented_app
from shared_config import METRICS_ENDPOINT
from shared_prometheus import EventLoopLagMonitor


async def test_series_appears_on_the_scrape() -> None:
    """``GET /metrics`` includes the histogram registered on the instrumentator registry."""
    registry = CollectorRegistry()
    app = instrumented_app(registry)
    EventLoopLagMonitor(registry)

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://metrics.test",
    ) as client:
        metrics_response = await client.get(METRICS_ENDPOINT)

    assert METRIC_NAME in metrics_response.text
