#!/usr/bin/env bash
# scripts/verify.sh — the verification ladder.
# Everything must be green before opening a PR.
# Cheap-to-expensive; stops at the first failure.
#
# Rust toolchain throughout: uv, ruff, ty, oxlint, ripgrep. See references/toolchain.md for
# what each replaced and — importantly — which guardrail moved where when it did.
#
# Cross-platform entry point: `just verify` (see justfile).
set -euo pipefail

cd "$(dirname "$0")/.."

step() { printf '\n\033[1;34m▶ %s\033[0m\n' "$1"; }
ok()   { printf '\033[1;32m✔ %s\033[0m\n' "$1"; }

# ── 0. Architecture guardrails (ripgrep) ────────────────────────────────────
# First because it is the fastest and catches the rules that matter most: no raw fetch(),
# no reaching around the generated client, no secrets reachable from the bundle.
step "Architecture guardrails"
python3 scripts/check_guardrails.py

# ── 1. Format + lint ────────────────────────────────────────────────────────
step "Lint — frontend (oxlint)"
(cd frontend && npx oxlint)

step "Lint + format — backend (ruff)"
(cd backend && uv run ruff check . && uv run ruff format --check .)

# ── 2. Frontend types + tests ───────────────────────────────────────────────
step "Typecheck — frontend"
(cd frontend && npx tsc --noEmit)

step "Tests — frontend"
(cd frontend && npx vitest run)

# ── 3. Backend types + tests ────────────────────────────────────────────────
step "Typecheck — backend (ty)"
(cd backend && uv run ty check)

step "Tests — backend"
(cd backend && uv run pytest)

# ── 4. API contract drift ───────────────────────────────────────────────────
# The step that keeps Pydantic the single source of truth.
step "API client drift check"
CLIENT_DIR="frontend/src/generated/api-client"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
GENERATED_OUT="$TMP" ./scripts/generate-api-client >/dev/null
if ! diff -r -q "$CLIENT_DIR" "$TMP" >/dev/null 2>&1; then
  printf '\033[1;31m✘ Generated API client is out of date.\033[0m\n'
  diff -r "$CLIENT_DIR" "$TMP" || true
  printf '\nThe backend contract changed. Run ./scripts/generate-api-client and commit the result.\n'
  exit 1
fi
ok "API client matches the backend schema"

# ── 5. Production builds ────────────────────────────────────────────────────
step "Build — frontend"
(cd frontend && npm run build)

step "Build — backend image"
docker build -q -t "${PWD##*/}-api:verify" backend >/dev/null

# ── 6. Browser path ─────────────────────────────────────────────────────────
# Without this rung, "responsive is a gate" and "smoke.spec.ts enforces 375px" are false:
# break the mobile layout, run verify.sh, see green, open a PR. Playwright starts both
# servers (frontend :5173, API :8000) so the CORS check is a real cross-origin request.
#
# The probe below asks whether the browser BINARY exists. An earlier version used
# `playwright install --dry-run`, which is documented as "don't install, just print info" —
# it exits 0 whether or not a browser is present, so the skip mechanism never owned the
# property it claimed and the rung silently ran (or didn't) regardless.
step "Browser smoke — desktop + 375px mobile, real cross-origin"
if (cd frontend && node -e "
  const fs = require('fs');
  try {
    const { chromium } = require('@playwright/test');
    process.exit(fs.existsSync(chromium.executablePath()) ? 0 : 1);
  } catch { process.exit(1); }
" >/dev/null 2>&1); then
  (cd frontend && npx playwright test)
else
  printf '\033[1;33m⚠ SKIPPED: Playwright browsers not installed.\033[0m\n'
  printf '  The responsive and CORS gates did NOT run. Install with:\n'
  printf '    cd frontend && npx playwright install --with-deps chromium\n'
  printf '  CI runs them regardless — see .github/workflows/verify.yml\n'
fi

printf '\n\033[1;32m✔ All checks passed.\033[0m\n'
