# justfile — task runner (just is Rust, cross-platform).
#
# Two reasons this exists rather than everyone memorising script paths:
#   1. `just verify` works identically on macOS, Linux and Windows — scripts/verify.sh is
#      bash, which was the package's one real portability gap.
#   2. Individual rungs are runnable on their own, so a fast inner loop doesn't mean
#      skipping the ladder entirely.
#
# Install: brew install just · cargo install just · winget install Casey.Just

set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

default:
    @just --list

# ── The gate ─────────────────────────────────────────────────────────────────

# Everything. Must be green before a PR.
verify:
    ./scripts/verify.sh

# Architecture guardrails only — milliseconds, run it often.
guard:
    python3 scripts/check_guardrails.py

# ── Inner loop ───────────────────────────────────────────────────────────────

dev-api:
    cd backend && uv run uvicorn app.main:app --reload

dev-web:
    cd frontend && npm run dev

# Lint + format, both sides. ruff and oxlint are Rust; this is near-instant.
lint:
    cd backend && uv run ruff check . && uv run ruff format --check .
    cd frontend && npx oxlint

fmt:
    cd backend && uv run ruff format . && uv run ruff check --fix .
    cd frontend && npx oxlint --fix

types:
    cd backend && uv run ty check
    cd frontend && npx tsc --noEmit

test:
    cd backend && uv run pytest
    cd frontend && npx vitest run

browser:
    cd frontend && npx playwright test

# ── Contract ─────────────────────────────────────────────────────────────────

# Regenerate the typed client after any schema change. Commit the diff.
gen:
    ./scripts/generate-api-client

# ── Data ─────────────────────────────────────────────────────────────────────

migrate name:
    cd backend && uv run alembic revision --autogenerate -m "{{name}}"
    @echo "Now READ the generated migration before committing it."

upgrade:
    cd backend && uv run alembic upgrade head

# Requires DEMO_DATABASE_URL — it will not fall back to DATABASE_URL. That is deliberate.
seed:
    ./scripts/seed-demo-data

# ── Setup ────────────────────────────────────────────────────────────────────

install:
    cd backend && uv sync
    cd frontend && npm ci
    cd frontend && npx playwright install --with-deps chromium
