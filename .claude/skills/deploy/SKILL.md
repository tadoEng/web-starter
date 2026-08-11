---
name: deploy
description: >
  Ship this product to preview or production — backend to Cloud Run, frontend to Vercel, with
  migrations, smoke test and recorded evidence. Use when asked to deploy, release, ship, push
  to production, roll back, or diagnose a failing deployment or build.
---

# Deploy

Follow every step. The convenience of one-call deploy tools is exactly why the procedure stays
explicit — a deploy that skipped the ladder is a deploy nobody can vouch for.

## Preflight

0. **Is setup done?** If this product has never deployed, `docs/SETUP.md` lists the accounts,
   Claude plugins and IAM grants only a human can create. Check it before starting — most
   first-deploy failures are a missing grant, not a bad build, and you cannot fix those from
   here. Say plainly which step is outstanding rather than attempting the deploy.
1. `./scripts/verify.sh` — must be green. Report the real output. If a step was skipped, say so.
2. Confirm the target: **preview** or **production**. If unstated, ask. Never assume production.
3. New env vars? They must exist in four places before deploying: `.env.example`, Vercel (per
   environment), Cloud Run, and `docs/DEPLOYMENT.md`. Names only in the first and last.
4. Any migration in this change? Read it. Destructive ones need a `docs/OPERATIONS.md` entry
   with a rollback procedure **before** deploying.

## Migrations

Apply deliberately, before the revision that depends on them — never at container start, where
concurrent instances race.

```bash
cd backend && alembic upgrade head
```

For anything touching existing data, prefer expand/contract: add + backfill + switch reads now,
drop in a later migration.

## Backend → Cloud Run

```bash
gcloud run deploy [SERVICE] --source ./backend --region [REGION]
```

Or the Cloud Run MCP server if connected. Either way, **record the revision ID** — it is the
rollback target.

## Frontend → Vercel

Push the branch; Vercel builds a preview. Production is a merge to `main`, not a manual
`--prod` deploy, unless the team has said otherwise.

If the build fails, read the build logs via the Vercel plugin rather than guessing.

## Order

Backend first, then frontend. The backend must be able to serve the previous frontend for the
window between the two.

## Smoke test — not optional

1. `GET /healthz` → 200, and the build SHA matches the revision just deployed. If it doesn't,
   the deploy didn't land; stop.
2. Log in with Google.
3. Complete the product's primary transaction end to end (see `docs/PRODUCT.md`).
4. Check Cloud Run logs for errors during the above.

## Report

State: target environment, revision ID, migration applied (or none), smoke test result, and any
new env vars. Deployment evidence beats assumptions — if something wasn't verified, say which.

## Rollback

Roll back first, diagnose second.

```bash
gcloud run services update-traffic [SERVICE] --to-revisions [PREVIOUS]=100 --region [REGION]
```

Vercel: promote the previous deployment. **If the bad revision shipped a migration, routing
traffic back does not undo the data change** — check the destructive migration log in
`docs/OPERATIONS.md` before assuming you are recovered.
