"""Immutable identity constants that must not be overridden by the environment.

The log identity for a task is ``dag_id`` and ``airflow_task``. ``APP_NAME`` is
the app directory name. Loaders use it to find this app's ``.env``. It is also
the GitHub user agent. It is not a deployment setting and it is not a log field.
"""

from typing import Final

APP_NAME: Final = "github_issues"
