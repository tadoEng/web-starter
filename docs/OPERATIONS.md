# OPERATIONS.md

How this product is run, recovered, and changed safely.

## Environments

| | Frontend | Backend | Database | Auth project | Bucket |
|---|---|---|---|---|---|
| local | Vite dev | uvicorn | [Neon dev branch] | [dev] | [dev bucket] |
| preview | Vercel preview | [Cloud Run preview] | [Neon branch] | [dev] | [dev bucket] |
| production | Vercel prod | Cloud Run prod | [Neon prod] | [prod] | [prod bucket] |

Preview **never** points at production data. Verify this whenever a new env var is added.

## Migrations

```bash
cd backend
alembic revision --autogenerate -m "describe the change"   # then READ the generated file
alembic upgrade head
```

- Migrations run as a deliberate step before deploying the revision that needs them — not
  automatically at container start (concurrent instances race).
- Prefer expand/contract for tables with real data: add + backfill + switch reads, then drop
  in a later migration.

### Destructive migration log

Every migration that drops or rewrites data gets an entry. No entry = it should not have shipped.

| Date | Migration | Data affected | Recoverable? | Rollback procedure |
|---|---|---|---|---|
| | | | | |

## Deploy

1. `./scripts/verify.sh` green.
2. New env vars in `.env.example`, Vercel (all envs), Cloud Run, and `docs/DEPLOYMENT.md`.
3. Apply migrations.
4. Deploy backend, then frontend.
5. Smoke test: `/healthz` returns the expected build SHA; log in; complete the primary
   transaction.
6. Record the revision ID.

## Rollback

Cloud Run revisions are immutable — rollback is routing traffic back:

```bash
gcloud run services update-traffic [SERVICE] --to-revisions [PREVIOUS_REVISION]=100 --region [REGION]
```

Vercel: promote the previous deployment from the dashboard.

**If the bad revision shipped a migration, rollback is not complete until the data question is
answered.** Check the destructive migration log before rolling back.

## Backups

- Neon: [point-in-time restore window, and how to restore]
- GCS: [versioning on/off, retention]
- Restore drill last performed: [date] — a backup you have never restored is a hypothesis.

## Incidents

1. Roll back first, diagnose second.
2. Capture: what broke, when, which revision, the correlation IDs.
3. Cloud Run logs, filtered by correlation ID, are the primary source.
4. Write it up below — briefly, and honestly.

| Date | What happened | Root cause | Fix | Prevention |
|---|---|---|---|---|
| | | | | |

## Routine checks

- [ ] Cloud Run error rate and p95 latency — [cadence]
- [ ] Neon storage and connection count — [cadence]
- [ ] Firebase project quota — [cadence]
- [ ] Dependency/security updates — [cadence]
