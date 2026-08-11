# PERSISTENCE.md — which store this repo uses

**This repo's profile: [ ] Neon Postgres   [ ] Google Sheets** — tick one, and record the
decision in `DECISIONS.md`.

Chosen once, at scaffold time. The repo contains exactly one implementation — no runtime
switch, no adapter interface, no factory. A pluggable data layer would be the repository
pattern this codebase deliberately refuses.

## Which one

| | **Neon Postgres** | **Google Sheets** |
|---|---|---|
| Rows | Unbounded | ~10k comfortably; 10M cells hard ceiling |
| Concurrent writers | Many | Few — last write wins |
| Transactions | Yes | **No** |
| Queries | SQL + indexes | Full read, then filter in memory |
| Latency | ~1–5 ms | ~200–800 ms per call |
| Humans editing data directly | No | **Yes — the whole point** |
| Schema change | Alembic migration | Add column, update header resolver |

**Sheets fits** when ops genuinely work in the sheet, data is small and grows slowly, writes
are occasional, and nothing must be atomic. **Sheets does not fit** money, multi-step
invariants, concurrent writers, tens of thousands of rows, or anything needing real queries.

## What never changes

Pydantic stays the contract authority. Authorization stays server-side with the four-case test
matrix. The error envelope, `verify.sh`, the drift gate, the guardrails and the browser smoke
are identical. Business logic stays in `app/services/` — **only that file's internals differ.**

If a route or a component changes because of the store, the seam leaked.

## Sheets profile — the constraints that bite

1. **No transactions.** If two writes must both land or neither: restructure to one write, or
   make it idempotent and retry-safe. If neither works, **the product needs Postgres** — that
   is a stop condition (`AGENTS.md`), not something to simulate in application code.
2. **Last write wins.** Two people editing the same row in the same minute means one edit
   vanishes silently. Say so before building anything where that matters.
3. **Quotas are a normal failure mode.** Per-minute read/write limits per project *and* per
   user. Retry with backoff and jitter, batch writes, cache reads. A page that reads the sheet
   once per component exhausts quota under three users.
4. **Access control is document-shaped.** The service account must be shared on the sheet
   (Editor to write). Anyone with link access bypasses your API entirely — that belongs in
   `SECURITY.md`, and the grant belongs in `DEPLOYMENT.md`.
5. **Header integrity is load-bearing.** Code addresses columns by name. Empty or duplicate
   headers raise `InvalidSheetSchema` rather than silently mis-reading — a human tidying the
   sheet must fail loudly, not corrupt reads.

## Migrating Sheets → Postgres later

The common path, and cheap **if the seam held**: add `app/models/`, init Alembic, rewrite
`app/services/` internals, keep every signature. Contract, generated client, frontend and
tests are unchanged. Do it when a real trigger fires — a transaction you need, a concurrency
bug you hit, growth past ~10k rows — and supersede the entry in `DECISIONS.md`.
