"""Mandatory keys merged with a subclass's extra fields."""

from collections.abc import Mapping
from dataclasses import dataclass

from shared_config import Environment
from shared_log_manager import ProcessIdentity
from shared_log_manager.testing import default_process_identity


@dataclass(frozen=True, slots=True, kw_only=True)
class _DagProcessIdentity(ProcessIdentity):
    """Stand-in for a category whose extra keys are not ``app``."""

    dag_id: str
    airflow_task: str

    def extra_fields(self) -> Mapping[str, str]:
        """Stamp the DAG identity fields.

        Returns:
            ``dag_id`` and ``airflow_task``.
        """
        return {"dag_id": self.dag_id, "airflow_task": self.airflow_task}


def test_resource_fields_include_mandatory_and_extra_keys() -> None:
    """The fixture identity stamps env, instance, app.version, and app."""
    identity = default_process_identity(
        env=Environment.STAGING,
        app_name="orders-api",
        app_version="9.9.9",
        instance="api-1",
    )

    fields = identity.resource_fields()

    assert fields["env"] == Environment.STAGING.value
    assert fields["instance"] == "api-1"
    assert fields["app.version"] == "9.9.9"
    assert fields["app"] == "orders-api"


def test_resource_fields_merge_category_specific_keys() -> None:
    """A subclass can stamp keys other than app."""
    identity = _DagProcessIdentity(
        env=Environment.PROD,
        app_version="1.2.3",
        instance="worker-1",
        dag_id="billing",
        airflow_task="charge",
    )

    fields = identity.resource_fields()

    assert fields["env"] == Environment.PROD.value
    assert fields["instance"] == "worker-1"
    assert fields["app.version"] == "1.2.3"
    assert fields["dag_id"] == "billing"
    assert fields["airflow_task"] == "charge"
    assert "app" not in fields
