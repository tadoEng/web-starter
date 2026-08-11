# DEPLOYMENT.md

Platforms, variable **names**, and procedures. **Never a secret value.**

## Where things live

| Thing | Platform | Identifier |
|---|---|---|
| Frontend | Vercel | project `[name]` |
| Backend | Google Cloud Run | service `[name]`, region `[region]` |
| Container images | Artifact Registry | `[repo path]` |
| Database | Neon | project `[name]` |
| Auth | Firebase | project `[dev]` / `[prod]` |
| Files | Google Cloud Storage | bucket `[dev]` / `[prod]` |

## Origins

| Environment | Frontend | API |
|---|---|---|
| local | http://localhost:5173 | http://localhost:8000 |
| preview | unique URL **per deployment** | [preview API URL] |
| production | [domain] | [API domain] |

**CORS.** Local and production use an exact `allow_origins` list matching this table. Preview
cannot — Vercel mints a new Origin per deployment, so a static list fails every preview. This
project's policy is:

> [ ] `allow_origin_regex` on the preview API only, anchored to this project:
>     `^https://[PROJECT]-[a-z0-9]+-[TEAM]\.vercel\.app$`
> [ ] a single fixed staging origin
> [ ] CI writes each preview URL into the preview API allowlist

Tick one. The regex must be anchored (`^`…`$`) and project-scoped — `https://.*\.vercel\.app`
trusts every Vercel deployment on the internet. Production never uses a regex.

## GCS signed URLs — required IAM

An attached Cloud Run service account has no private key, so signing goes through the IAM API.
Without this the app deploys fine and fails on the first upload:

- Enable `iamcredentials.googleapis.com` (Service Account Credentials API).
- Grant the runtime service account `roles/iam.serviceAccountTokenCreator` **on itself**
  (`iam.serviceAccounts.signBlob`).
- Smoke-test a real upload *and* download in preview.

Done for this project: [ ] preview  [ ] production

## Environment variables

### Frontend (Vercel) — every `VITE_*` value is public

| Name | Purpose | Set in |
|---|---|---|
| `VITE_API_BASE_URL` | Backend origin | all three, different per env |
| `VITE_FIREBASE_API_KEY` | Firebase web config | preview/prod |
| `VITE_FIREBASE_AUTH_DOMAIN` | Firebase web config | preview/prod |
| `VITE_FIREBASE_PROJECT_ID` | Firebase web config | preview/prod |

### Backend (Cloud Run / Secret Manager)

| Name | Purpose | Secret? |
|---|---|---|
| `DATABASE_URL` | Neon pooled connection string | yes |
| `FIREBASE_PROJECT_ID` | Token audience to verify against | no |
| `GOOGLE_APPLICATION_CREDENTIALS` / workload identity | GCS + Firebase Admin | yes |
| `GCS_BUCKET` | File bucket name | no |
| `CORS_ORIGINS` | Comma-separated allowlist | no |
| `ENVIRONMENT` | `local` / `preview` / `production` | no |

Adding a variable means updating: `.env.example`, Vercel (all environments), Cloud Run, and
this table. All four.

## Deploying

### Frontend
Push → Vercel builds a preview → review → merge to `main` → production.
`vercel.json` must rewrite all routes to `/index.html` so SPA routes survive a refresh.

### Backend
```bash
gcloud run deploy [SERVICE] --source ./backend --region [REGION] --allow-unauthenticated
```
`--allow-unauthenticated` means "the internet may reach this URL" — the app's own auth is the
Firebase token check. Production settings: min instances 0, max instances `[n]`, concurrency
`[n]`, least-privilege service account, secrets from Secret Manager.

## Migrations

Applied deliberately, before deploying the revision that depends on them. See
`docs/OPERATIONS.md`.

## Smoke test

1. `GET /healthz` → 200, and the build SHA matches the revision just deployed.
2. Log in with Google.
3. Complete the primary transaction end to end.
4. Check Cloud Run logs for errors during the above.

Record the evidence in the PR or deploy note. Deployment evidence beats assumptions.

## Rollback

See `docs/OPERATIONS.md` — roll back first, diagnose second.
