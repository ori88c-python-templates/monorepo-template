"""Port selection, and token rewrites that survive string escapes."""

from pathlib import Path

from helpers.names import AppIdentity, next_app_port, replace_identity, replace_symbol

_COMPOSE = Path(__file__).resolve().parents[2] / "compose.yaml"

_PROOF = AppIdentity(name="github_report", category="task_runner", port=None)
_NEW = AppIdentity(name="nightly_export", category="task_runner", port=None)


def test_next_port_skips_comments_and_stays_at_least_8081() -> None:
    """Commented ports do not count, and the first app still starts at 8081."""
    assert next_app_port("") == 8081
    assert next_app_port("# SERVER__PORT=9000\n") == 8081
    ports = "SERVER__PORT=8081\nSERVER__PORT=8082\n"
    assert next_app_port(ports) == 8083


def test_published_compose_port_reserves_the_number() -> None:
    """A host mapping in Compose still counts when the env example is absent."""
    compose = '    ports:\n      - "127.0.0.1:8090:8090"\n'
    assert next_app_port(compose) == 8091


def test_minio_published_ports_do_not_reserve_an_http_port() -> None:
    """MinIO's API and console ports are infrastructure, not app ports."""
    compose = '    ports:\n      - "127.0.0.1:9000:9000"\n      - "127.0.0.1:9001:9001"\n'
    assert next_app_port(compose) == 8081


def test_current_compose_leaves_the_first_http_port_at_8081() -> None:
    """The shipped Compose stack does not consume the first HTTP app port."""
    compose = _COMPOSE.read_text(encoding="utf-8")
    assert next_app_port(compose) == 8081


def test_a_longer_key_that_ends_with_server_port_is_ignored() -> None:
    """``FOO_SERVER__PORT`` is not the HTTP bind setting."""
    assert next_app_port("FOO_SERVER__PORT=9000\n") == 8081


def test_an_indented_commented_server_port_is_ignored() -> None:
    """Compose comments are indented. They must not reserve a port."""
    assert next_app_port("  # SERVER__PORT=9000\n") == 8081
    assert next_app_port('    # SERVER__PORT: "9002"\n') == 8081


def test_an_inline_commented_server_port_is_ignored() -> None:
    """A live assignment may carry a comment. The comment is not a port."""
    assert next_app_port("REDIS__HOST=redis  # SERVER__PORT=9000\n") == 8081


def test_an_indented_commented_published_port_is_ignored() -> None:
    """A commented host mapping is not a reservation."""
    assert next_app_port('  # - "127.0.0.1:9000:9000"\n') == 8081


def test_a_prefixed_server_port_token_is_ignored() -> None:
    """``xSERVER__PORT`` is not the HTTP bind setting."""
    assert next_app_port("xSERVER__PORT=9000\n") == 8081


def test_resource_name_that_matches_the_proof_app_is_left_alone() -> None:
    """``GITHUB_REPORT`` is a resource segment, not the ``github_report`` app token."""
    source = "GITHUB_REPORT__OUTPUT_DIR_PATH=github_reports\nAPP_NAME = github_report\n"

    rewritten = replace_identity(source, _PROOF, _NEW)

    assert rewritten == "GITHUB_REPORT__OUTPUT_DIR_PATH=github_reports\nAPP_NAME = nightly_export\n"


def test_symbol_after_an_escape_is_rewritten_and_a_suffix_is_not() -> None:
    """The same boundary applies to the directory and distribution names."""
    assert replace_symbol(r"a\ngithub_report b", "github_report", "x") == r"a\nx b"
    assert replace_symbol("xgithub_report", "github_report", "x") == "xgithub_report"
    assert replace_symbol("github_report_db", "github_report", "x") == "github_report_db"
