"""The production SDK does not sleep through a GitHub rate-limit reset."""

from typing import Any

import httpx2
import pytest
from githubkit import GitHub
from githubkit.auth import UnauthAuthStrategy
from githubkit.exception import RequestFailed

from github_client import GithubClient
from shared_config import GithubConnectionConfig
from shared_log_manager import LogManager

_RATE_LIMIT: dict[str, Any] = {
    "resources": {
        "core": {"limit": 60, "remaining": 59, "reset": 1700000000, "used": 1},
        "search": {"limit": 10, "remaining": 9, "reset": 1700000000, "used": 1},
    }
}


async def test_a_rate_limit_response_is_attempted_once(log_manager: LogManager) -> None:
    """A 403 with ``Retry-After`` fails the run instead of waiting for the reset."""
    requests: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        """Answer the startup probe, then reject the next call once.

        Args:
            request: The outgoing call githubkit built.

        Returns:
            A rate-limit payload, or HTTP 403 with ``Retry-After``.
        """
        requests.append(request)
        if request.url.path.endswith("/rate_limit"):
            return httpx2.Response(200, json=_RATE_LIMIT)
        return httpx2.Response(
            403,
            json={"message": "API rate limit exceeded"},
            headers={"Retry-After": "60"},
        )

    github = GitHub(
        UnauthAuthStrategy(),
        async_transport=httpx2.MockTransport(handler),
        http_cache=False,
        auto_retry=False,
    )
    client = GithubClient(
        GithubConnectionConfig(),
        log_manager.get_child_logger("GithubClient"),
        "github_report",
        github=github,
    )
    await client.start()
    try:
        with pytest.raises(RequestFailed):
            await client.search_repositories_by_stars("acme", 1)
    finally:
        await client.stop()

    search_requests = [request for request in requests if "search" in request.url.path]
    assert len(search_requests) == 1
