---
name: feature
description: >
  Build a complete product feature end to end — backend, contract, frontend, tests, evidence.
  Use for whole-capability requests like "add invitations", "build expense approval", "let
  managers export a report", where the work crosses the database, the API and the UI.
---

# Build a feature

Orchestrates the specialist skills; does not repeat them. Each step below hands off to the skill
that owns it — follow that skill's rules there, then come back.

## 1. Product check — before any code

Answer these. If you can't, ask rather than guess:

- **Who** does this serve, and what can they do that they couldn't before?
- **What is the success state** — what's true when it works?
- **Who must NOT be able to do it?** This is the authorization spec, and it is the step most
  often skipped. Write it as a table of role → allowed.
- **What is explicitly out of scope** for this pass?

**If the request is broad or vague** — "build project management", "add a dashboard" — stop and
run the **`product-shaping`** skill first. It produces the bounded brief this skill builds
against. Excellent code for the wrong product is the most expensive failure available here, and
it is cheapest to prevent at this exact moment.

If the answers change `docs/PRODUCT.md`, update it in this change.

## 2. Plan the slice

State the plan before implementing: tables touched, endpoints added, pages added, and the
authorization rule for each mutation. Keep it to a few lines. If the plan requires an
architectural boundary to move — a queue, a cache, a second datastore, logic in the frontend —
**stop here** and propose it per `AGENTS.md`.

Build one thin vertical slice first, end to end, before adding breadth. A feature that is 80%
backend and 0% visible is not 80% done.

## 3. Data — `db-migration` skill

Only if the schema changes. Model → autogenerate → **read the migration** → apply → test.

## 4. API — `api-endpoint` skill

Schemas → route → service → authorization → tests for all four authz cases → regenerate the
client. The regenerated `frontend/src/generated/` diff belongs in this change.

## 5. UI — `frontend-page`, or `frontend-craft` for anything visual

- **Routine wiring** (one more screen following an established pattern) → `frontend-page`:
  route → generated-client query hook → components → five async states → tests.
- **A new surface, a redesign, a dashboard, or anything where the layout is the work** →
  `frontend-craft`. It owns hierarchy, composition, responsive decisions and rendered evidence.
  Wiring a page correctly and having it look generic are two different failures.

## 6. Evidence

- `./scripts/seed-demo-data` first — an empty database renders an empty UI and proves nothing
  about long titles, null fields, status variety or pagination.
- `./scripts/verify.sh` green — report the real output.
- Exercise the feature in a real browser. Attach **a desktop screenshot and a mobile (375px)
  screenshot**, plus one error or empty state.
- State plainly what you did not cover.

## 7. Self-review — `review` skill

Run it before handing over, particularly the boundary checks. Reviewing your own work with the
checklist catches more than re-reading the diff does.

## Order matters

Backend → contract → frontend, in that order. Building UI against a shape you intend to add
later means hand-writing the type you were told never to hand-write, and it is the single most
common way this architecture rots.

## Scope discipline

Do what was asked. If you spot something adjacent worth fixing, mention it — don't fold it in.
A feature PR that also reformats three files is a PR nobody can review properly.
