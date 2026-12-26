"""Identity construction rejects untraceable or colliding fields."""

from collections.abc import Mapping
from dataclasses import dataclass

import pytest

from shared_config import Environment
from shared_log_manager import ProcessIdentity
from shared_log_manager.testing import default_process_identity


@dataclass(frozen=True, slots=True, kw_only=True)
class _CollidingProcessIdentity(ProcessIdentity):
    """Identity whose extra fields reuse a reserved log key."""

    def extra_fields(self) -> Mapping[str, str]:
        """Return a reserved key so construction fails.

        Returns:
            A mapping that collides with ``env``.
        """
        return {"env": "shadow"}


@dataclass(frozen=True, slots=True, kw_only=True)
class _EmptyDagProcessIdentity(ProcessIdentity):
    """DAG identity whose extra values can be blank."""

    dag_id: str
    airflow_task: str

    def extra_fields(self) -> Mapping[str, str]:
        """Stamp the DAG identity fields.

        Returns:
            ``dag_id`` and ``airflow_task``.
        """
        return {"dag_id": self.dag_id, "airflow_task": self.airflow_task}


def test_empty_app_name_is_rejected() -> None:
    """A blank app field would make every record untraceable."""
    with pytest.raises(ValueError, match="app_name"):
        default_process_identity(app_name="")


def test_empty_instance_is_rejected() -> None:
    """A blank host field would make every record untraceable."""
    with pytest.raises(ValueError, match="instance"):
        default_process_identity(instance="")


def test_empty_app_version_is_rejected() -> None:
    """A blank version field would make every record untraceable."""
    with pytest.raises(ValueError, match="app_version"):
        default_process_identity(app_version="")


def test_reserved_extra_key_is_rejected() -> None:
    """An extra field must not overwrite env, context, or the other reserved keys."""
    with pytest.raises(ValueError, match="reserved"):
        _CollidingProcessIdentity(
            env=Environment.DEV,
            app_version="0.1.0",
            instance="api-1",
        )


def test_empty_extra_value_is_rejected() -> None:
    """A blank extra field would make every record untraceable."""
    with pytest.raises(ValueError, match="dag_id"):
        _EmptyDagProcessIdentity(
            env=Environment.DEV,
            app_version="0.1.0",
            instance="worker-1",
            dag_id="",
            airflow_task="charge",
        )
