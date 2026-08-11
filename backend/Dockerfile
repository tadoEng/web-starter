# Cloud Run container, built with uv (Rust) — typically a several-fold faster image build
# than pip, and it installs from uv.lock so the image matches what you tested.
FROM ghcr.io/astral-sh/uv:0.12.3-python3.13-bookworm-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Dependencies first, without the app, so this layer caches across code changes.
# --frozen means "fail if uv.lock is stale" rather than silently resolving something new.
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev

COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# ── Runtime: no uv, no build tooling, just the venv and the app ──────────────
FROM python:3.13-slim-bookworm

# Cloud Run streams stdout/stderr to Cloud Logging — unbuffered, or logs arrive late and out
# of order, which makes an incident harder than it needs to be.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/app/.venv/bin:$PATH"

RUN useradd --create-home --uid 10001 appuser
WORKDIR /app
COPY --from=builder --chown=appuser:appuser /app /app
USER appuser

# Cloud Run injects PORT and it is NOT always 8080 — bind to it, never to a literal.
ENV PORT=8080
EXPOSE 8080

# NOTE: migrations are NOT run here. Several instances start concurrently and would race.
# Apply them as a deliberate step before deploying the revision — see docs/OPERATIONS.md.
CMD exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --workers 1
