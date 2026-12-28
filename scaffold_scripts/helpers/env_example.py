"""Write the assigned server port into one app's ``.env.example``."""

import re
from typing import Final

from helpers.errors import ScaffoldError

_PORT_LINE: Final = re.compile(r"(?m)^SERVER__PORT=.*$")


def set_app_env_port(text: str, port: int) -> str:
    """Replace the ``SERVER__PORT`` line with ``port``.

    Args:
        text: App env example copied from the blueprint.
        port: Port assigned to this HTTP app.

    Returns:
        The env example with the assigned port.

    Raises:
        ScaffoldError: The file has no ``SERVER__PORT`` line.
    """
    updated, count = _PORT_LINE.subn(f"SERVER__PORT={port}", text, count=1)
    if count != 1:
        message = ".env.example has no SERVER__PORT line."
        raise ScaffoldError(message)
    return updated
