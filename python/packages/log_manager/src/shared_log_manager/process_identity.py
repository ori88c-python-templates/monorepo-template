"""Process identity stamped on every log record of one process."""

import socket
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Final

from shared_config import Environment

ENV_KEY: Final = "env"
APP_KEY: Final = "app"
INSTANCE_KEY: Final = "instance"
APP_VERSION_KEY: Final = "app.version"
_LOGGER_NAME_KEY: Final = "context"
_MESSAGE_KEY: Final = "msg"
_TIMESTAMP_KEY: Final = "ts"
_LEVEL_KEY: Final = "level"
_RESERVED_KEYS: Final = frozenset(
    {
        ENV_KEY,
        INSTANCE_KEY,
        APP_VERSION_KEY,
        _LOGGER_NAME_KEY,
        _MESSAGE_KEY,
        _TIMESTAMP_KEY,
        _LEVEL_KEY,
    }
)


@dataclass(frozen=True, slots=True, kw_only=True)
class ProcessIdentity(ABC):
    """Mandatory process fields stamped on every record.

    ``instance`` defaults to the host name. ``app_version`` stays required: the
    composition root looks up the installed distribution and injects it. A
    subclass adds the category-specific keys through :meth:`extra_fields`.
    ``LogManager`` copies :meth:`resource_fields` and does not look up the host
    name or the installed version itself.

    Attributes:
        env: Deployment environment. :meth:`resource_fields` stamps ``env.value``.
        app_version: Installed distribution version.
        instance: Host name. Defaults to ``socket.gethostname()``.
    """

    env: Environment
    app_version: str
    instance: str = field(default_factory=socket.gethostname)

    def __post_init__(self) -> None:
        """Reject an identity that cannot stamp a traceable record.

        Raises:
            ValueError: If a mandatory field is empty, if an extra value is empty,
                or if :meth:`extra_fields` uses a reserved log key.
        """
        self._validate_non_empty_fields()
        self._validate_no_colliding_keys()
        self._validate_non_empty_extra_fields()

    @abstractmethod
    def extra_fields(self) -> Mapping[str, str]:
        """Return the category-specific fields stamped beside the mandatory keys.

        Returns:
            Extra log keys and values. Keys must not collide with ``env``,
            ``instance``, ``app.version``, ``context``, ``msg``, ``ts``, or
            ``level``. Values must be non-empty.
        """

    def resource_fields(self) -> MappingProxyType[str, str]:
        """Merge the mandatory keys with :meth:`extra_fields`.

        Returns:
            A read-only mapping ``LogManager`` stamps on every record.
        """
        extra_field_by_key = dict(self.extra_fields())
        return MappingProxyType(
            {
                ENV_KEY: self.env.value,
                INSTANCE_KEY: self.instance,
                APP_VERSION_KEY: self.app_version,
                **extra_field_by_key,
            }
        )

    def _validate_non_empty_fields(self) -> None:
        """Reject an empty mandatory identity field.

        Raises:
            ValueError: If ``env``, ``instance``, or ``app_version`` is empty.
        """
        if not self.env:
            raise ValueError("env must be non-empty so records can be traced to an environment.")
        if not self.instance:
            raise ValueError("instance must be non-empty so records can be traced to a host.")
        if not self.app_version:
            raise ValueError("app_version must be non-empty so records can be traced to a release.")

    def _validate_no_colliding_keys(self) -> None:
        """Reject an extra key that would overwrite a reserved log field.

        Raises:
            ValueError: If :meth:`extra_fields` reuses a reserved log key.
        """
        extra_field_by_key = dict(self.extra_fields())
        colliding_keys = _RESERVED_KEYS.intersection(extra_field_by_key)
        if colliding_keys:
            colliding_list = ", ".join(sorted(colliding_keys))
            raise ValueError(
                f"extra identity fields must not reuse reserved log keys: {colliding_list}."
            )

    def _validate_non_empty_extra_fields(self) -> None:
        """Reject an empty category-specific identity value.

        Raises:
            ValueError: If any value from :meth:`extra_fields` is empty.
        """
        extra_field_by_key = self.extra_fields()
        for key, value in extra_field_by_key.items():
            if not value:
                raise ValueError(
                    f"{key} must be non-empty so records can be traced to that identity field."
                )
