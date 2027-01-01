"""Airflow process identity stamped on every log record of one task."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from shared_log_manager import ProcessIdentity

_DAG_ID_KEY: Final = "dag_id"
_AIRFLOW_TASK_KEY: Final = "airflow_task"


@dataclass(frozen=True, slots=True, kw_only=True)
class AirflowDagProcessIdentity(ProcessIdentity):
    """Airflow identity: the mandatory fields plus ``dag_id`` and ``airflow_task``.

    Attributes:
        dag_id: Airflow DAG id.
        airflow_task: Airflow task id for this process.
    """

    dag_id: str
    airflow_task: str

    def __post_init__(self) -> None:
        """Reject blank Airflow fields, then the mandatory identity fields.

        Raises:
            ValueError: If ``dag_id`` or ``airflow_task`` is empty, or if a base
                identity check fails.
        """
        self._validate_non_empty_airflow_fields()
        super().__post_init__()

    def _validate_non_empty_airflow_fields(self) -> None:
        """Reject a blank DAG id or task id.

        Raises:
            ValueError: If ``dag_id`` or ``airflow_task`` is empty.
        """
        if not self.dag_id:
            raise ValueError("dag_id must be non-empty so records can be traced to a DAG.")
        if not self.airflow_task:
            raise ValueError("airflow_task must be non-empty so records can be traced to a task.")

    def extra_fields(self) -> Mapping[str, str]:
        """Stamp the Airflow DAG and task ids.

        Returns:
            ``{"dag_id": dag_id, "airflow_task": airflow_task}``.
        """
        return {_DAG_ID_KEY: self.dag_id, _AIRFLOW_TASK_KEY: self.airflow_task}
