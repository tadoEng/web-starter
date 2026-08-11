# DECISIONS.md

Append-only log of architecture decisions. Newest last. Never edit an old entry — supersede it
with a new one, and link back.

Anything that fires the stop condition in `AGENTS.md` lands here after it's approved.

---

## [YYYY-MM-DD] Baseline stack

**Context.** New product; small team; needs to move fast without being rewritten in three
weeks.

**Decision.** React + Vite + TypeScript on Vercel (static SPA); FastAPI + Pydantic on Google
Cloud Run; Neon PostgreSQL; Firebase Auth for identity; GCS for files; TypeScript client
generated from FastAPI's OpenAPI as the single API contract; one monorepo.

**Consequences.** No SSR and no server-side data fetching in the frontend — every read goes
through the generated client. Backend owns all business logic and authorization. Adding
infrastructure requires a decision entry here.

**Rejected.** Next.js full-stack (most of it is unused once the backend is Cloud Run, and
Server Actions create an ambiguous home for business logic). Rust/Axum (slower to build in,
smaller pool of contributors and examples for this class of product). Cloud SQL (more
infrastructure than the product currently needs).

---

## [YYYY-MM-DD] [Next decision]

**Context.** [What forced this — the requirement, not the preference.]

**Decision.** [The smallest change that satisfies it.]

**Consequences.** [What this now makes easy, and what it makes harder or more expensive.]

**Rejected.** [What else was considered and why not.]
