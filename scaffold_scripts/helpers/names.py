"""App names, categories, and the ports those names publish."""

import re
from dataclasses import dataclass
from typing import Final

from shared_config import validate_app_name

from helpers.errors import ScaffoldError

FASTAPI: Final = "fastapi"
FASTMCP: Final = "fastmcp"
TASK_RUNNER: Final = "task_runner"
AIRFLOW_DAG: Final = "airflow_dag"
CATEGORIES: Final = frozenset({FASTAPI, FASTMCP, TASK_RUNNER, AIRFLOW_DAG})
NO_PORT_CATEGORIES: Final = frozenset({TASK_RUNNER, AIRFLOW_DAG})
MINIMUM_PORT: Final = 8081
_INFRA_PUBLISHED_PORTS: Final = frozenset({9000, 9001})

_SYMBOL: Final = r"A-Za-z0-9_"
_ESCAPE_LETTERS: Final = "abfnrtv"
_SERVER_PORT: Final = re.compile(
    r"(?m)^[^\n]*?(?<![A-Za-z0-9_])SERVER__PORT[:=]\s*\"?(\d+)",
)
_PUBLISHED_PORT: Final = re.compile(
    r"(?m)^.*127\.0\.0\.1:(\d+):\d+",
)
_CATEGORY: Final = re.compile(r'(?m)^type = "(fastapi|fastmcp|task_runner|airflow_dag)"\s*$')


@dataclass(frozen=True)
class AppIdentity:
    """One installed app, in the spellings the repo uses for it.

    ``name`` is the directory and the import package. ``distribution_name``
    is the uv project and the Compose service. ``port`` is the published
    server port. ``None`` means this operation does not assign a port.
    """

    name: str
    category: str
    port: int | None

    @property
    def distribution_name(self) -> str:
        """Return the hyphenated project name."""
        return self.name.replace("_", "-")


def require_category(category: str) -> str:
    """Return ``category`` when it is a template this repo can copy.

    Raises:
        ScaffoldError: The category is not ``fastapi``, ``fastmcp``, ``task_runner``,
            or ``airflow_dag``.
    """
    if category not in CATEGORIES:
        message = (
            f"Category must be fastapi, fastmcp, task_runner, or airflow_dag. Got {category!r}."
        )
        raise ScaffoldError(message)
    return category


def require_app_name(name: str) -> str:
    """Return ``name`` when it can be a directory and an installed app.

    Raises:
        ScaffoldError: ``validate_app_name`` rejected the name.
    """
    try:
        return validate_app_name(name)
    except ValueError as exc:
        raise ScaffoldError(str(exc)) from exc


def category_from_pyproject(text: str) -> str:
    """Return the ``[tool.monorepo]`` type in an app ``pyproject.toml``.

    Raises:
        ScaffoldError: The table or the type value is missing.
    """
    section = re.search(r"(?ms)^\[tool\.monorepo\]\n(.*?)(?=^\[|\Z)", text)
    if section is None:
        message = "App pyproject.toml has no [tool.monorepo] type."
        raise ScaffoldError(message)
    match = _CATEGORY.search(section.group(1))
    if match is None:
        message = "App pyproject.toml has no [tool.monorepo] type."
        raise ScaffoldError(message)
    return match.group(1)


def _active_line(line: str) -> str | None:
    """Return ``line`` without a comment, or ``None`` when the line is inactive.

    A line whose first non-whitespace character is ``#`` is a comment, including
    indented Compose comments. An unquoted inline ``#`` tail is dropped so a
    commented ``SERVER__PORT`` on a live assignment does not reserve a port.
    """
    stripped = line.lstrip()
    if not stripped or stripped.startswith("#"):
        return None
    uncommented, _separator, _comment = line.partition("#")
    return uncommented


def _active_text(text: str) -> str:
    """Return ``text`` with blank lines and comments removed."""
    active_lines: list[str] = []
    source_lines = text.splitlines()
    for line in source_lines:
        active = _active_line(line)
        if active is not None:
            active_lines.append(active)
    return "\n".join(active_lines)


def server_ports(text: str) -> list[int]:
    """Return active ``SERVER__PORT`` assignments and published Compose ports.

    Commented lines are ignored, including indented comments and inline ``#``
    tails. Compose uses ``SERVER__PORT: "8081"`` and a published mapping
    ``127.0.0.1:8081:8081``. The env example uses ``SERVER__PORT=8081``.
    MinIO publishes 9000 and 9001; those host ports are not HTTP app ports.
    """
    active = _active_text(text)
    assigned = [int(number) for number in _SERVER_PORT.findall(active)]
    published_ports = [int(number) for number in _PUBLISHED_PORT.findall(active)]
    app_ports: list[int] = []
    for port in published_ports:
        is_http_app_port = port >= MINIMUM_PORT and port not in _INFRA_PUBLISHED_PORTS
        if is_http_app_port:
            app_ports.append(port)
    return assigned + app_ports


def app_server_port(text: str) -> int | None:
    """Return the first active ``SERVER__PORT`` in an app env example."""
    ports = [int(number) for number in _SERVER_PORT.findall(_active_text(text))]
    if not ports:
        return None
    return ports[0]


def next_app_port(*texts: str) -> int:
    """Return the next published port.

    The value is one above the highest server port in ``texts``, and at
    least ``8081``.
    """
    ports = [port for text in texts for port in server_ports(text)]
    highest = max(ports, default=MINIMUM_PORT - 1)
    return max(highest, MINIMUM_PORT - 1) + 1


def identifier_boundary(extra: str = "") -> str:
    r"""Return the lookbehind that opens a whole-token match.

    A token starts where the previous character is not an identifier
    character. Inside a Python string literal, ``"\nGITHUB_REPORT__..."``
    puts the letter ``n`` right before the token, so a plain lookbehind
    would read the token as the tail of ``n``. The letter that closes a
    backslash escape is a boundary too.

    Args:
        extra: Characters that also count as identifier characters, such
            as ``-`` for a distribution name.

    Returns:
        A regex fragment with no capturing group.
    """
    return rf"(?:(?<![{_SYMBOL}{extra}])|(?<=\\[{_ESCAPE_LETTERS}]))"


def replace_symbol(text: str, old: str, new: str) -> str:
    """Replace ``old`` where it is a whole token, hyphens included."""
    if old in {new, ""}:
        return text
    pattern = re.compile(rf"{identifier_boundary('-')}{re.escape(old)}(?![{_SYMBOL}-])")
    return pattern.sub(lambda _match: new, text)


def replace_identity(text: str, source: AppIdentity, target: AppIdentity) -> str:
    """Replace ``source`` spellings with ``target`` spellings.

    When the directory name and the distribution name are the same token,
    every occurrence becomes the new directory name. Callers then set
    distribution slots (project name, script, image command) explicitly.
    Env names no longer contain the app name, so they are not rewritten.
    """
    if source.distribution_name != source.name:
        text = replace_symbol(text, source.distribution_name, target.distribution_name)
    return replace_symbol(text, source.name, target.name)


def require_port(text: str, name: str) -> int:
    """Return the env-example port for ``name``.

    Raises:
        ScaffoldError: The app ``.env.example`` has no server port.
    """
    port = app_server_port(text)
    if port is None:
        message = f"App '{name}' has no SERVER__PORT in .env.example."
        raise ScaffoldError(message)
    return port
