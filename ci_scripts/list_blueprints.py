"""Print the blueprint categories and test suites under python/_templates."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from helpers.directory_lists import (
    blueprint_categories,
    blueprint_suites,
    write_github_output_list,
)


def main(argv: Sequence[str] | None = None) -> None:
    """Print the category and suite lists as JSON, and append them for Actions.

    Args:
        argv: CLI arguments. ``None`` reads the process arguments.
    """
    parser = argparse.ArgumentParser(
        prog="list_blueprints.py",
        description="Print the blueprint directories and test suites under python/_templates.",
    )
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument(
        "--github-output",
        type=Path,
        help="Append categories=<json list> and suites=<json list> for GitHub Actions.",
    )
    args = parser.parse_args(argv)
    python_dir = args.repo_root / "python"
    categories = blueprint_categories(python_dir)
    suites = blueprint_suites(python_dir)
    if args.github_output is not None:
        write_github_output_list(args.github_output, "categories", categories)
        with args.github_output.open("a", encoding="utf-8") as handle:
            handle.write("suites=" + json.dumps(suites) + "\n")
    sys.stdout.write(json.dumps({"categories": categories, "suites": suites}) + "\n")


if __name__ == "__main__":
    main()
