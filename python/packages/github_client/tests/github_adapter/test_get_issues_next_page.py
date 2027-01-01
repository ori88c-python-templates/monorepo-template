"""Fetching continues onto the next issues page until ``MAX_ISSUES`` is filled."""

from fake_github_search import build_client_factory, github_issue

from github_client import GithubAdapter
from shared_config import GithubIssuesConfig
from shared_log_manager import LogManager


async def test_a_next_link_fetches_the_second_page_until_max_issues(
    log_manager: LogManager,
) -> None:
    """Two kept issues require page two when the first page advertised a next link."""
    client, mocked = build_client_factory(log_manager)(
        issues=[github_issue(number=2, state="open")],
        issues_have_next_page=True,
        issues_second_page=[github_issue(number=3, state="closed")],
    )
    adapter = GithubAdapter(client, log_manager.get_child_logger("GithubAdapter"))
    config = GithubIssuesConfig(MAX_ISSUES=2, MAX_PAGES=2)
    await client.start()
    try:
        issues = await adapter.get_issues(config)
    finally:
        await client.stop()

    assert [issue.issue_number for issue in issues] == [2, 3]
    issue_requests = [
        request for request in mocked.requests if request.url.path.rstrip("/").endswith("/issues")
    ]
    assert len(issue_requests) == 2
    expected_path = f"/repos/{config.OWNER}/{config.REPO}/issues"
    assert all(request.url.path.rstrip("/").endswith(expected_path) for request in issue_requests)
