# ARCHITECTURE.md — [PRODUCT NAME]

Why this repository is shaped the way it is. `AGENTS.md` is the rules; this is the reasoning.

## Shape

```
┌───────────────────────────────────────┐
│              Vercel                   │
│  React + Vite + TypeScript            │
│  Tailwind + shadcn/ui                 │
│  React Router · TanStack Query        │
│  React Hook Form + Zod                │
│         STATIC FRONTEND ONLY          │
└─────────────────┬─────────────────────┘
                  │ HTTPS / JSON
                  │ generated API client
                  ▼
┌───────────────────────────────────────┐
│          Google Cloud Run             │
│  Python 3.13 · FastAPI · Pydantic     │
│  SQLAlchemy 2 · Alembic               │
│        ALL BUSINESS LOGIC HERE        │
└──────────────┬──────────────┬─────────┘
               ▼              ▼
        Neon PostgreSQL     Google Cloud Storage

              Firebase Auth (identity only)
```

## Why a static SPA and not Next.js

The hosting decision (frontend on Vercel, backend on Cloud Run) does not require Next.js —
Vercel deploys plain Vite builds directly. Once the backend is a separate service, most of
Next.js is machinery without a job.

The benefit we actually want is **unambiguity**. With a static SPA there is no Server Action,
no route handler, no server component — so there is no plausible-looking wrong place to put a
database query or an authorization check. The rule "all business logic is in the backend" is
enforced by there being nowhere else to put it.

We would revisit this only for genuine SSR/SEO needs.

## Request lifecycle

1. Browser signs in with Firebase, receives an ID token.
2. Generated API client attaches the token as `Authorization: Bearer …`.
3. FastAPI dependency verifies the token (Firebase Admin SDK) and loads the local `users` row.
4. Route authorizes — role and ownership — then delegates to `app/services/`.
5. Service does the work in a transaction, returns domain objects.
6. Route serializes through an explicit `response_model`.
7. TanStack Query caches the result; components read from the cache.

Nothing in steps 3–6 has a frontend equivalent. Client-side role checks exist only to avoid
showing a button that would be rejected anyway.

## The API contract

```
Pydantic (backend/app/schemas/) → FastAPI OpenAPI → @hey-api/openapi-ts → frontend/src/generated/
```

Python owns every request and response shape. The generated client is **checked in**, so a
diff under `frontend/src/generated/` is a visible API change in review, and `scripts/verify.sh` fails if it
is stale. This is why hand-written TypeScript DTOs are a defect: they can drift silently, and
the whole point of the pipeline is that drift is impossible to miss.

## Error contract

Every error response carries a machine-readable code plus a message safe to show a user:

```json
{ "code": "project_not_found", "message": "That project no longer exists.", "detail": null }
```

| Status | Means | Frontend behaviour |
|---|---|---|
| 400 | Malformed request the client can fix | Show message |
| 401 | Not authenticated | Redirect to login |
| 403 | Authenticated, not permitted | Show message, don't retry |
| 404 | Absent (or hidden by policy — see `SECURITY.md`) | Empty state |
| 409 | Conflict / stale write | Show message, offer refresh |
| 422 | Validation failed | Map to field errors |
| 429 | Rate limited | Back off, show retry timing |
| 5xx | Our fault | Generic message + correlation ID |

Exception strings and SQL fragments never reach a user. They are logged server-side against
the correlation ID that the client is shown, so support can join the two.

## Layering inside the backend

```
api/       thin — parse, authorize, delegate, return
services/  business logic, the testable seam
models/    SQLAlchemy
schemas/   Pydantic — the public contract
db/ auth/  infrastructure
```

No repository pattern, no DDD layers, no hexagonal architecture. Adding one endpoint should
not require learning an abstraction first. `services/` is the only seam, and it is enough at
this size.

## Things deliberately absent

Terraform, Kubernetes, Redis, Celery, microservices, GraphQL, SSR, Prometheus/Grafana/OTel.
Each has a stated trigger that would justify adding it; until a trigger fires, adding one is a
cost with no benefit. Any addition is recorded in `DECISIONS.md`.

## Known trade-offs

| We gave up | To get | Revisit if |
|---|---|---|
| SSR / SEO on app routes | One unambiguous home for logic | Public content pages need indexing |
| A shared TS/Python type source | Python as the single authority | — |
| Instant cold responses (scale to zero) | Near-zero idle cost | Cold starts hurt the primary transaction |
| [add yours] | | |
