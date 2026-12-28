"""``from app.main import main`` writes the CSV report and exits 0."""

import csv
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from tests.conftest import owned_env_key


def test_run_writes_the_popular_repos_csv_and_exits_zero(tmp_path: Path) -> None:
    """The subprocess reads a temp discovered env file and a scrubbed child environment.

    Args:
        tmp_path: Directory the CSV is written into. The path is absolute so the
            process working directory does not choose the file. Discovery is
            pointed here, and owned config keys are removed from the child
            environment, so neither a developer ``.env`` nor a developer shell
            can change the run.
    """
    output_dir = tmp_path / "github_reports"
    env_lines = [
        "GITHUB__REPOS_LIMIT=3",
        "LOGGER__MIN_LOG_LEVEL=info",
        f"GITHUB_REPORT__OUTPUT_DIR_PATH={output_dir.as_posix()}",
    ]
    token = os.environ.get("GITHUB__TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        env_lines.append(f"GITHUB__TOKEN={token}")
    (tmp_path / ".env").write_text("\n".join(env_lines) + "\n", encoding="utf-8")
    env = {key: value for key, value in os.environ.items() if not owned_env_key(key)}
    env["MONOREPO_ROOT"] = str(tmp_path)

    result = subprocess.run(
        [sys.executable, "-c", "from app.main import main; main()"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    assert "lifecycle.task_runner.creating" in result.stdout
    assert "csv_report.written" in result.stdout
    assert "task_runner.run.completed" in result.stdout

    filename = f"{datetime.now(UTC):%Y_%m_%d}_popular_github_repos.csv"
    path = output_dir / filename
    rows = list(csv.reader(path.read_text(encoding="utf-8").splitlines()))
    assert rows[0] == ["rank", "name", "stars", "forks", "language"]
    data = rows[1:]
    assert [row[0] for row in data] == ["1", "2", "3"]
    stars = [int(row[2]) for row in data]
    assert stars == sorted(stars, reverse=True)
    assert all(row[1] for row in data)
