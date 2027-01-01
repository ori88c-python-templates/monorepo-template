"""Read layered env files and copy values into resource models.

Values are validated once, by the target ``BaseModel``. They are never round-tripped
through ``model_dump()``, which would replace a ``SecretStr`` with a redacted string
and then parse that redaction back into the model.
"""

import os
import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

from pydantic import BaseModel

from shared_config.names import validate_app_name

_RESOURCE_NAME: Final = re.compile(r"^[A-Z][A-Z0-9_]*$")
_ENV_FILE_NAME: Final = ".env"
_CHECKOUT_APPS_DIR: Final = Path("python") / "apps"
_IMAGE_APPS_DIR: Final = Path("apps")


class DiscoverEnvFiles:
    """Sentinel: discover the layered env files instead of taking a caller path."""


DISCOVER_ENV_FILES: Final = DiscoverEnvFiles()


def repo_root() -> Path:
    """Return the monorepo root.

    ``MONOREPO_ROOT`` wins when it is set to a non-empty value. Otherwise the root
    is the nearest parent of this package that contains both ``python/pyproject.toml``
    and ``README.md``.

    Returns:
        Absolute path of the repository root.

    Raises:
        FileNotFoundError: If ``MONOREPO_ROOT`` is unset and no parent directory has
            both markers.
    """
    override = os.environ.get("MONOREPO_ROOT")
    if override:
        return Path(override).resolve()
    return _find_root(Path(__file__).resolve())


def _find_root(start: Path) -> Path:
    """Walk parents of ``start`` for the monorepo markers.

    Args:
        start: File or directory inside the tree being searched.

    Returns:
        The directory that contains both markers.

    Raises:
        FileNotFoundError: If the walk reaches the filesystem root without a match.
    """
    for parent in start.parents:
        has_workspace = (parent / "python" / "pyproject.toml").is_file()
        has_readme = (parent / "README.md").is_file()
        if has_workspace and has_readme:
            return parent
    message = (
        f"Cannot find the monorepo root from {start}. Set MONOREPO_ROOT or keep "
        "python/pyproject.toml and README.md at the repository root."
    )
    raise FileNotFoundError(message)


def resolve_env_files(
    env_file: Path | DiscoverEnvFiles | None,
    *,
    app_name: str | None = None,
) -> tuple[Path, ...]:
    """Resolve a loader's ``env_file`` argument to the files that should be layered.

    Discovery checks those paths on disk. A missing discovered file is skipped.
    ``merged_environ`` later reads the files that exist.

    Args:
        env_file: The sentinel to discover files, ``None`` to skip files, or a path
            the caller chose. A caller path replaces discovery of both the root file
            and the app file.
        app_name: App directory name. When discovery is on, the app file is layered
            after the root file. Checkout layout uses ``python/apps/<app_name>/.env``.
            Image layout uses ``apps/<app_name>/.env``. Omit ``app_name`` for a
            non-app process such as Alembic.

    Returns:
        Existing files in priority order, lowest first. A missing discovered file is
        omitted rather than treated as an error.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        FileNotFoundError: If the caller passed a path and that path is not a file,
            or if root discovery fails while using the sentinel.
    """
    if app_name is not None:
        validate_app_name(app_name)
    if env_file is None:
        return ()
    if not isinstance(env_file, DiscoverEnvFiles):
        if not env_file.is_file():
            message = f"Env file does not exist: {env_file}"
            raise FileNotFoundError(message)
        return (env_file,)
    return _discover_env_files(app_name)


def _discover_env_files(app_name: str | None) -> tuple[Path, ...]:
    """Collect the root env file and, when named, the installed app env file.

    Existing files are read later by ``merged_environ``.

    Args:
        app_name: Validated app directory name, or ``None`` to read only the root file.

    Returns:
        Existing files, root first and app second.
    """
    root = repo_root()
    discovered: list[Path] = []
    root_candidate = root / _ENV_FILE_NAME
    if root_candidate.is_file():
        discovered.append(root_candidate)
    if app_name is None:
        return tuple(discovered)
    app_candidate = _app_env_file(root, app_name)
    if app_candidate is not None:
        discovered.append(app_candidate)
    return tuple(discovered)


def _app_env_file(root: Path, app_name: str) -> Path | None:
    """Return the first existing app env file for the checkout or image layout.

    Args:
        root: Repository or image root.
        app_name: Validated app directory name.

    Returns:
        The checkout path when that file exists, otherwise the image path when
        that file exists, otherwise ``None``.
    """
    checkout_candidate = root / _CHECKOUT_APPS_DIR / app_name / _ENV_FILE_NAME
    if checkout_candidate.is_file():
        return checkout_candidate
    image_candidate = root / _IMAGE_APPS_DIR / app_name / _ENV_FILE_NAME
    if image_candidate.is_file():
        return image_candidate
    return None


def merged_environ(env_files: Sequence[Path]) -> dict[str, str]:
    """Merge env files with the process environment.

    Later files overwrite earlier ones. Keys are uppercased. The process environment
    overwrites every file. An explicit empty value in the process environment still
    wins over the files. Each path in ``env_files`` is read from disk.

    Args:
        env_files: Files to read, lowest priority first.

    Returns:
        Uppercase names mapped to their values.
    """
    env_value_by_key: dict[str, str] = {}
    for env_file in env_files:
        env_value_by_key.update(_parse_env_file(env_file))
    for key, value in os.environ.items():
        env_value_by_key[key.upper()] = value
    return env_value_by_key


def _parse_env_file(path: Path) -> dict[str, str]:
    """Parse a dotenv-style file.

    Full-line comments and blank lines are skipped. ``export `` is optional.
    A value wrapped in matching single or double quotes loses those quotes.
    Inline comments are kept, so a password may contain ``#``. The file is read
    from disk.

    Args:
        path: Existing env file.

    Returns:
        Uppercase names mapped to their values. A later line overwrites an earlier one.
    """
    env_value_by_key: dict[str, str] = {}
    env_file_lines = path.read_text(encoding="utf-8").splitlines()
    for raw_line in env_file_lines:
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line.removeprefix("export ").strip()
        key, separator, value = line.partition("=")
        if not separator:
            continue
        key = key.strip().upper()
        value = value.strip()
        opening = value[:1]
        if opening in {'"', "'"} and opening != value and value.endswith(opening):
            value = value[1:-1]
        if key:
            env_value_by_key[key] = value
    return env_value_by_key


def fields_from_values(
    model: type[BaseModel],
    *,
    env_prefix: str,
    values: Mapping[str, str],
    exclude: frozenset[str],
) -> dict[str, str]:
    """Collect raw strings for ``model`` fields from an already merged mapping.

    This helper reads no files. Callers that already hold ``merged_environ``
    output use it so the same paths are not parsed twice.

    Args:
        model: Resource model whose field names are the env leaves.
        env_prefix: Uppercase-insensitive prefix, including the trailing ``__`` when
            the leaf is nested. An empty prefix matches field names exactly.
        values: Uppercase env names mapped to their values.
        exclude: Field names that must not be filled from this prefix. Used so
            ``POSTGRES__DATABASE`` is not treated as ``PostgresConfig.DATABASE``.

    Returns:
        Field name to raw string, for fields that were set. Omitted fields keep
        their model defaults.
    """
    prefix = env_prefix.upper()
    field_name_by_upper = {name.upper(): name for name in model.model_fields if name not in exclude}
    raw_value_by_field: dict[str, str] = {}
    for key, value in values.items():
        if not key.startswith(prefix):
            continue
        field_name = field_name_by_upper.get(key.removeprefix(prefix))
        if field_name is not None:
            raw_value_by_field[field_name] = value
    return raw_value_by_field


def fields_from_env(
    model: type[BaseModel],
    *,
    env_prefix: str,
    env_files: Sequence[Path],
    exclude: frozenset[str],
) -> dict[str, str]:
    """Collect raw strings for ``model`` fields that are present in the environment.

    Each path in ``env_files`` is read from disk.

    Args:
        model: Resource model whose field names are the env leaves.
        env_prefix: See ``fields_from_values``.
        env_files: Already resolved files, lowest priority first.
        exclude: Field names that must not be filled from this prefix. Used so
            ``POSTGRES__DATABASE`` is not treated as ``PostgresConfig.DATABASE``.

    Returns:
        Field name to raw string, for fields that were set. Omitted fields keep
        their model defaults.
    """
    return fields_from_values(
        model,
        env_prefix=env_prefix,
        values=merged_environ(env_files),
        exclude=exclude,
    )


def load_model[T: BaseModel](
    model: type[T],
    *,
    env_prefix: str,
    env_file: Path | DiscoverEnvFiles | None,
    app_name: str | None = None,
    exclude: frozenset[str] = frozenset(),
) -> T:
    """Validate ``model`` from the environment.

    Discovery and an explicit path both read env files from disk. The process
    environment wins over every file.

    Args:
        model: Resource model to construct.
        env_prefix: See ``fields_from_env``.
        env_file: Loader argument, resolved here.
        app_name: App directory name used to discover the app env file. ``None``
            reads only the root file during discovery.
        exclude: Field names skipped while reading this prefix.

    Returns:
        The validated model.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier.
        ValidationError: If a required field is missing or a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    resolved = resolve_env_files(env_file, app_name=app_name)
    raw = fields_from_env(model, env_prefix=env_prefix, env_files=resolved, exclude=exclude)
    return model.model_validate(raw)


def load_app_resource[T: BaseModel](
    model: type[T],
    app_name: str,
    resource: str,
    *,
    env_file: Path | DiscoverEnvFiles | None = DISCOVER_ENV_FILES,
) -> T:
    """Validate an app-owned model from ``<RESOURCE>__*``.

    Named loaders such as :func:`shared_config.logger_config.create_logger_config`,
    :func:`shared_config.github_connection_config.load_github_connection_config`,
    and :func:`shared_config.object_storage_config.load_object_storage_config`
    stay the API for models this package owns. An app calls this for a model
    that lives in that app, so the env file rules are not copied.
    Discovery reads the root and app env files from disk.

    Args:
        model: Resource model whose field names are the env leaves.
        app_name: App directory name, such as ``github_report``. Selects the app
            ``.env`` during discovery.
        resource: Uppercase segment in front of the field, such as ``GITHUB``.
        env_file: Files to merge under the process environment. Omit it to discover
            the root ``.env`` and the app ``.env`` when those files exist. Pass
            ``None`` to ignore files. Pass a path to read that file only. The
            process environment wins over every file.

    Returns:
        The validated model. Unset fields keep their defaults.

    Raises:
        ValueError: If ``app_name`` is not a lowercase identifier, or if
            ``resource`` is not an uppercase identifier.
        ValidationError: If a required field is missing or a value is invalid.
        FileNotFoundError: If ``env_file`` cannot be resolved.
    """
    if _RESOURCE_NAME.fullmatch(resource) is None:
        message = f"resource {resource!r} must match {_RESOURCE_NAME.pattern}"
        raise ValueError(message)
    prefix = f"{resource}__"
    return load_model(model, env_prefix=prefix, env_file=env_file, app_name=app_name)
