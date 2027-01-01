# syntax=docker/dockerfile:1
# Build from the python/ workspace directory:
#   docker build -f apps/github_issues/Dockerfile .
# The ignore file is python/.dockerignore.

FROM python:3.14-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

COPY pyproject.toml uv.lock ./
COPY packages ./packages
COPY apps ./apps

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --package github-issues --no-dev --no-editable

FROM python:3.14-slim-bookworm AS runtime

RUN apt-get update \
    && apt-get install -y --no-install-recommends dumb-init \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 65532 app \
    && useradd --system --uid 65532 --gid app --create-home --home-dir /home/app --shell /usr/sbin/nologin app \
    && mkdir -p /home/app/airflow \
    && chown -R app:app /home/app

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    HOME=/home/app \
    AIRFLOW_HOME=/home/app/airflow \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MONOREPO_ROOT=/app

USER app

# dumb-init is PID 1 and forwards SIGTERM. The executor supplies --json-string or --json-path.
# A bare run exits 2.
ENTRYPOINT ["dumb-init", "--"]
CMD ["python", "-m", "airflow.sdk.execution_time.execute_workload"]
