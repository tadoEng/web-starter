---
name: api-endpoint
description: >
  Add or change a backend API endpoint on this product, keeping Pydantic as the single contract
  authority and regenerating the TypeScript client. Use when asked to add an endpoint, expose
  data to the frontend, change a request or response shape, or wire a new backend capability
  into a page.
---

# Add an API endpoint

Read `AGENTS.md` first. The contract flows one way: **Pydantic → OpenAPI → generated TS**.
Nothing downstream is written by hand.

## Steps

1. **Schemas** — request and response models in `backend/app/schemas/`. Declare types, ranges,
   lengths and enums here; validation is Pydantic's job, not the handler's.

2. **Route** — `backend/app/api/<resource>.py`, registered on the router in `main.py`. Keep it
   thin: parse, authorize, delegate, return. Always set an explicit `response_model` so OpenAPI
   is accurate and internal fields can't leak.

3. **Logic** — `backend/app/services/<resource>.py`. This is the testable seam. Business rules
   in a route handler are a defect.

4. **Authorization** — on the route, stated explicitly. Firebase established *who*; you decide
   *may they*. Never trust a user ID from the request body.

5. **Tests** — `backend/tests/`:
   - service behaviour (the happy path and the interesting edge)
   - the route
   - **one per authorization case**: no token → 401, wrong role → 403, wrong owner → 403/404
     (per `docs/SECURITY.md`), correct → 2xx

6. **Regenerate**

   ```bash
   ./scripts/generate-api-client
   ```

   Commit the `frontend/src/generated/` diff as part of this change. A schema change without a regenerated
   client is incomplete, and `verify.sh` will fail on the drift check.

7. **Frontend** — a TanStack Query hook in `frontend/src/api/` using the **generated** types.
   Never a hand-written interface, never a raw `fetch()`.

8. `./scripts/verify.sh`

## Conventions

- Plural noun resources: `/api/projects`, `/api/projects/{project_id}`.
- Verbs live in HTTP methods. `POST /api/projects/{id}/archive` is fine for a real state
  transition; `POST /api/doProjectStuff` is not.
- **List endpoints paginate by default**, with a hard maximum page size. An unbounded list is an
  outage with a delay fuse.
- UTC ISO-8601 timestamps. IDs opaque to the frontend.
- Errors follow the contract in `docs/ARCHITECTURE.md`: machine-readable code + safe message.
  Never an exception string or SQL fragment.

## Stop

If the endpoint seems to need a queue, a cache, a second data store, or logic in the frontend —
stop and propose it per the stop condition in `AGENTS.md`.
