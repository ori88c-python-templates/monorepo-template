"""Task-runner process identity stamped on every log record."""

from collections.abc import Mapping
from dataclasses import dataclass

from shared_log_manager import ProcessIdentity
from shared_log_manager.process_identity import APP_KEY


@dataclass(frozen=True, slots=True, kw_only=True)
class TaskRunnerProcessIdentity(ProcessIdentity):
    """Task-runner identity: the mandatory fields plus the log ``app`` name.

    Attributes:
        app_name: Log ``app`` identity. Production passes ``APP_NAME``.
    """

    app_name: str

    def __post_init__(self) -> None:
        """Reject a blank ``app`` field, then the mandatory identity fields.

        Raises:
            ValueError: If ``app_name`` is empty, or if a base identity check fails.
        """
        self._validate_app_name()
        super().__post_init__()

    def _validate_app_name(self) -> None:
        """Reject a blank log ``app`` name.

        Raises:
            ValueError: If ``app_name`` is empty.
        """
        if not self.app_name:
            raise ValueError("app_name must be non-empty so records can be traced to an app.")

    def extra_fields(self) -> Mapping[str, str]:
        """Stamp the task-runner ``app`` field.

        Returns:
            ``{"app": app_name}``.
        """
        return {APP_KEY: self.app_name}
