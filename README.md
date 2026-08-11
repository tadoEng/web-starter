# Web Starter

A proven starting point for small internal web products built with Claude Code.

**React + Vite** on Vercel · **FastAPI** on Cloud Run · **Firebase Auth** · **Postgres**
Architecture guardrails, Claude skills, a generated API client, browser tests and CI included.

---

## For Claude Code users

**You do not need to understand this starter before you begin.** Open the repository and say:

> Read CLAUDE.md and AGENTS.md. Use product-shaping first. I want to build …
> Do not implement until the first vertical slice and its permissions are defined.

That is genuinely all you need to know to start. Everything below is reference.

---

## Prerequisites

`just install` wires the project together; it does not install the toolchain itself. On a clean
machine, get these first — otherwise the documented first command fails before the starter can
help you:

| Need | macOS | Check |
|---|---|---|
| Node 22+ | `brew install node` | `node -v` |
| uv | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `uv --version` |
| just | `brew install just` | `just --version` |
| Docker | [Docker Desktop](https://docs.docker.com/desktop/) | `docker --version` |

Docker is only needed for the backend-image rung of `just verify`; everything else runs without
it, and CI builds the image regardless.

## Start here

1. Click **Use this template** → create a **private** repository
2. Clone it
3. `just install` — uv sync, npm ci, Playwright browsers
4. `just verify` — should be green
5. Open it in Claude Code and say the paragraph above

### One post-template step: make CI count

Template creation copies files and branches — **not repository settings.** Your new repo gets
the workflows but no enforcement. After the first CI run completes, protect `main` and require
`verify`, `browser-smoke` and `sheets-profile`:

```bash
gh api -X PUT repos/OWNER/REPO/branches/main/protection --input - <<'JSON'
{
  "required_status_checks": {
    "strict": true,
    "contexts": ["verify", "browser-smoke", "sheets-profile"]
  },
  "enforce_admins": true,
  "required_pull_request_reviews": null,
  "restrictions": null
}
JSON
```

Branch protection on a **private** repo needs GitHub Pro/Team; it is free on public repos. If
your plan doesn't include it, CI still runs and still gives you evidence — but merge
enforcement is procedural, so say so in the repo rather than assuming the gate exists.

> **The included `Project` feature is a reference vertical slice, not product boilerplate.**
> It exists so CI proves the whole pipe works — FastAPI → OpenAPI → generated client → React →
> browser. Replace it with your first real workflow rather than building around it. Otherwise
> an HR app quietly becomes ProjectManagerButForHR.

## The workflow

```
idea
 → product-shaping     define the smallest complete workflow
 → PRODUCT.md          agreed before any code
 → feature             backend → contract → UI
 → generated client    never hand-written
 → frontend-craft      hierarchy, states, responsive
 → browser evidence    desktop + 375px screenshots
 → verify              must be green
```

## Example first message

> We want an internal HR leave-management tool. Employees submit leave requests, their manager
> approves or rejects, HR can view all requests. Start with product-shaping. Keep v1 to the
> smallest complete workflow. Do not implement yet.

Expect Claude to come back with roles, the primary transaction, permissions, and an explicit
*not in v1* list. Approve that before asking for implementation.

## What this enforces

Not advice — these fail the build:

- API types come from FastAPI/OpenAPI; **no hand-written frontend DTOs, no raw `fetch()`**
- The backend owns authorization; the UI may hide a control, the API must reject the call
- The frontend never reaches the database
- Every screen works at **375px** with no horizontal page scroll
- A **real cross-origin** browser CORS check (not an HTTP client pretending to be a browser)
- Generated-client drift gate — a backend schema change cannot leave the repo green
- Errors use one envelope; exception strings never reach users or logs
- Destructive and production actions require human approval
- `just verify` passes before merge

## Claude skills

Embedded in `.claude/skills/`. You normally don't invoke them — Claude picks them by task.

| Skill | For |
|---|---|
| `product-shaping` | Vague idea → bounded brief. Spec only, never implements. |
| `feature` | A whole capability across backend, contract and UI |
| `api-endpoint` | One endpoint + its authorization tests |
| `db-migration` | Schema change |
| `frontend-page` | One screen wired to the generated client |
| `frontend-craft` | Visual quality — build / refactor / audit |
| `review` | Pre-PR verification and boundary checks |
| `deploy` | Preflight → migrations → deploy → smoke test → rollback |

## Commands

```bash
just install    # uv sync + npm ci + browsers
just verify     # the full ladder — green before merge
just guard      # architecture guardrails only (milliseconds)
just dev-api    # FastAPI, reload
just dev-web    # Vite
just gen        # regenerate the typed client after a schema change
just seed       # deterministic demo data
just browser    # Playwright, incl. the 375px gate
```

## Stack

**Frontend** React · Vite · TypeScript · TanStack Query · React Hook Form + Zod · shadcn/ui
**Backend** FastAPI · Pydantic · SQLAlchemy 2 · Alembic
**Platform** Vercel · Cloud Run · Firebase Auth · Neon Postgres · GCS
**Tooling** uv · ruff · ty · oxlint · just — Rust where it pays

## Persistence

**Postgres by default.** Google Sheets is available as a scaffold-time alternative
(`profiles/sheets/`) for very small, low-concurrency tools where transactions aren't needed and
last-write-wins is acceptable.

**Anything with approvals, money, or employee data should use Postgres.** If an operation needs
two writes to both land or neither, Sheets cannot provide it — see `docs/PERSISTENCE.md`.

## Before deploying

**`docs/SETUP.md`** — the one-time list of things only a person can do: install the Vercel /
Neon / Firebase / GitHub plugins, create the accounts, sign in to the CLIs, grant the IAM roles.
Claude inherits that access and handles deployment from there.

Then read `docs/PRODUCT.md`, `docs/SECURITY.md` and `docs/DEPLOYMENT.md`.
Never put production secrets on a development machine.

## Where to look next

```
README.md          how to start                    ← you are here
CLAUDE.md          Claude-specific notes
AGENTS.md          the rules of this repository
.claude/skills/    repeatable procedures
docs/              why the repo is shaped this way
```

## License

MIT — see `LICENSE`.

## Philosophy

Build quickly, but keep the boundaries boring and explicit.
Documents state the contract. Code enforces what can be enforced.
Tests prove the mechanism owns the property. CI proves the pieces work together.

---

*Starter version: v1.0.0. Repositories created from this template have independent histories —
later starter releases won't flow in automatically, which is deliberate. Adopt changes
explicitly rather than letting your architecture shift under you.*
