"""Connection loader reads token and timeout, and ignores search keys."""

from pathlib import Path

from shared_config import load_github_connection_config


def test_loader_reads_token_and_timeout(tmp_path: Path) -> None:
    """``GITHUB__TOKEN`` and ``GITHUB__REQUEST_TIMEOUT_SECONDS`` land on the connection model."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "GITHUB__TOKEN=ghs_test\n"
        "GITHUB__REQUEST_TIMEOUT_SECONDS=7\n"
        "GITHUB__ORG_URL=https://github.com/python\n",
        encoding="utf-8",
    )
    loaded = load_github_connection_config("github_report", env_file=env_file)
    assert loaded.TOKEN is not None
    assert loaded.TOKEN.get_secret_value() == "ghs_test"
    assert loaded.REQUEST_TIMEOUT_SECONDS == 7
    assert not hasattr(loaded, "ORG_URL")
