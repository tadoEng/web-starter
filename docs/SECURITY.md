# SECURITY.md — boundary contract

One or two pages. Purpose: answer the questions an agent would otherwise improvise.

## Trust boundaries

| Boundary | Trusted? | Enforcement |
|---|---|---|
| Browser → API | No | Firebase token verified server-side on every request |
| Authenticated user → their own data | Partly | Ownership checked per resource in the service layer |
| Authenticated user → others' data | No | 403/404 per policy below |
| API → Neon | Yes | Private connection string, pooled |
| Browser → GCS | No | Short-lived signed URLs, single object + method |
| Third-party webhooks | No | [signature verification — describe, or state "none accepted"] |

## Identity vs permission

Firebase Auth establishes identity only. All authorization decisions are made by FastAPI.
Client-side role checks are UX; the server rejects independently and there is a test for it.

**Existence-leak policy:** a non-owner requesting an existing resource gets **[403 | 404]**.
[Why.]

## Input limits

| Limit | Value |
|---|---|
| Max request body | [e.g. 1 MB] |
| Max upload size | [e.g. 25 MB] |
| Allowed upload MIME types | [list] |
| Default / max page size | [e.g. 25 / 100] |
| Rate limits | [which endpoints, what limit] |
| CORS allowed origins | local / preview / production — [list] |

## Secrets

Names in `.env.example`; values in Vercel env settings, Cloud Run env, and Secret Manager.
Never in git, never in docs, never in the frontend bundle. Every `VITE_*` value is public.

Rotation: [who rotates what, how often, and what breaks during rotation].

## Logging

Structured JSON with a correlation ID. Never logged: auth headers, tokens, passwords, full
request bodies on auth routes, [any product-specific PII].

## Known accepted risks

| Risk | Why accepted | Revisit when |
|---|---|---|
| [e.g. no CSRF token — API is token-auth, not cookie-auth] | … | … |

## Reporting

[Where a vulnerability report goes, and who owns triage.]
