# Google Sheets persistence profile

Copy these files in **only if** `docs/DECISIONS.md` records Sheets as this repo's store.
The default scaffold is Postgres and ships none of this — a repo contains exactly one store.

```bash
cp -R profiles/sheets/backend/. backend/
cd backend && uv sync --extra sheets
```

Then in `.env`: set `SHEET_ID`, leave `DATABASE_URL` blank, and share the spreadsheet with
your service account (Editor to write, Viewer to read).

What you get: `app/store/sheets.py` — one authenticated client with retry/backoff that treats
429 as expected, and a header-based column resolver so code says `row["Status"]` rather than
column `G`. Only `app/services/` should import it.

On this profile there is no Alembic, no `app/models/`, and **no transactions**. Read
`references/persistence.md` before building anything where two writes must both land.
