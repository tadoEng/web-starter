---
name: db-migration
description: >
  Change this product's database schema safely via Alembic. Use when asked to add or alter a
  table or column, add an index or constraint, backfill data, or drop something from the
  database.
---

# Database migration

## First: which persistence profile is this repo on?

Check `docs/DECISIONS.md`. If it says **Google Sheets**, this skill does not apply — there is
no Alembic and no `app/models/`. A schema change is: add the column to the sheet, update the
header resolver in `app/store/sheets.py`, update the Pydantic schema, regenerate the client.
Record any **rename** in `docs/OPERATIONS.md` — it is a breaking change even without a
migration, and the header resolver is what makes it survivable. Then stop; the rest of this
file is Postgres-only.

## Postgres

**Alembic is the only path.** Never run DDL against a database by hand, and never against
production regardless of who asks.

## Steps

1. Change the SQLAlchemy model in `backend/app/models/`.

2. Generate:

   ```bash
   cd backend && alembic revision --autogenerate -m "describe the change"
   ```

3. **Read the generated file before committing it.** Autogenerate reliably gets enum changes,
   server defaults, and index names wrong. This step is not a formality.

4. Apply locally and confirm:

   ```bash
   alembic upgrade head
   ```

5. Add or update the affected tests. A migration with no test touching the new column is a
   column nobody has proven works.

6. `./scripts/verify.sh`

## Safety rules

- **Expand/contract for any table with real data.** Add the column, backfill, switch reads —
  then drop in a *later* migration. Two safe deploys beat one clever one.
- **Multi-step invariants go in one transaction**, inside a service function. If two writes
  must both land or neither, they are one unit of work.
- **Indexes ship with the migration that creates the query pattern**, not later.
- **Every query stays bounded.** If this migration enables a new read path, check it paginates.

## Destructive changes

Dropping a column or table is a **data deletion**, even if the code stopped reading it last
week. Before writing one:

1. Confirm nothing reads it — search the whole repo, not just the obvious module.
2. Add an entry to the destructive migration log in `docs/OPERATIONS.md`: what data is lost,
   whether it is recoverable, and the rollback procedure.
3. Confirm the Neon restore window covers the mistake you might be about to make.
4. Say plainly in your summary that the change is destructive and irreversible. Don't bury it.

## Neon branches

Test against a branch, not production. Branches are instant and cheap — that is what they are
for. If the Neon plugin is installed, create the branch through it and point your local
`DATABASE_URL` at it.

## Deploying

Migrations run as a deliberate step **before** the revision that needs them — never at
container start, where concurrent Cloud Run instances race each other.
