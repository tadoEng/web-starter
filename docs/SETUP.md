# SETUP.md — one-time setup, then Claude takes over

Do this once per product. It is the short list of things **only a person can do** — sign in,
accept terms, pay, grant permissions. After that, tell Claude to deploy and it can handle the
rest, because it inherits the access you just granted.

You do not need this to start building. `just install && just verify` and the whole
product-shaping → feature → verify loop work with nothing below. Come here when you want the
app to exist on the internet.

---

## The boundary

| Only you can do this | Claude does this afterwards |
|---|---|
| Create accounts, accept terms | Deploy a Cloud Run revision |
| Add a billing account | Read build and runtime logs |
| Sign in via OAuth in a browser | Create and query Neon branches |
| Paste a secret value | Run migrations as a deliberate step |
| Grant an IAM role | Roll back to a previous revision |
| Approve a destructive or production action | Smoke-test and report the evidence |

Claude will not — and by `.claude/settings.json` cannot — create a GCP project, delete a
service, or run `alembic downgrade`. If it asks you to do one of those, that is the design
working, not a limitation to route around.

---

## 1. Claude Code integrations (~5 minutes)

Without these, Claude is blind to your infrastructure and will ask you to read dashboards.

Install from **[claude.com/plugins](https://claude.com/plugins)** — one click each, or `/plugin`
in Claude Code:

- [ ] **Vercel** — deployments, build logs, env config
- [ ] **Neon** — branches, SQL, schema
- [ ] **Firebase** — auth users, rules
- [ ] **GitHub** — issues, PRs, CI status

**Cloud Run has no plugin.** This repo ships it as an MCP server in `.mcp.json`; Claude Code
asks you to approve it on first use — say yes. It is pinned to a reviewed version.

> Don't also add Vercel/Neon/Firebase to `.mcp.json`. Plugin *and* MCP entry for the same
> service loads two copies of the toolset every session and gives Claude two similar tools to
> choose between.

### Recommended, once you need them

Not required to build. Each one earns its place against a mechanism this repo already has —
add them when the matching need is real, not preemptively.

| Plugin | Why it fits this architecture |
|---|---|
| **Playwright** | The browser gates *are* Playwright. `frontend-craft` says render before judging, and the CORS + 375px checks are a required rung — this lets Claude drive them directly instead of only through `just browser`. |
| **Context7** | Live documentation lookup. Building this starter, stale knowledge caused four real failures: a wrong `@hey-api/openapi-ts` config key, a uv Docker tag that doesn't exist, `devices['iPhone 13']` silently implying WebKit, and `playwright install --dry-run` not meaning what it looks like. Every one was checkable against current docs. |
| **Sentry** | Only once you have real users. The error envelope already emits a correlation ID for exactly this — Sentry is the other end of that thread. Skip it on day one; `docs/ARCHITECTURE.md` keeps observability deliberately minimal. |
| **Figma** | Only if your team actually designs in Figma. `frontend-craft`'s rule is reuse → extend → invent; if a design system exists, this is where it lives. |

### Do not install

Restraint here is architectural, not fussiness. A tool in the session is a path the agent can
take.

- **Supabase, Railway, Netlify, Cloudflare** — these cover the same layers this stack already
  chose. With a Supabase tool loaded, "just use Supabase auth" becomes a plausible next step
  for an agent mid-feature, and your architecture drifts without anyone deciding to change it.
  Adding a platform is a stop condition (`AGENTS.md`), not a convenience.
- **Chrome DevTools** — overlaps Playwright. Two browser toolsets mainly produce wrong-tool
  picks.
- **Semgrep** — reasonable, but `scripts/check_guardrails.py` and ruff's security rules already
  cover this repo's stated boundaries. Add it when you have a specific finding it would catch.
- **Stripe** — only if you actually take payments. Internal tools usually don't.

Linear, Slack and similar are fine — they're workflow tools, unrelated to this architecture, so
they're a personal preference rather than a recommendation here.

### The cost of each one

Every connected plugin is code running with your credentials, another token to rotate, and one
more similar-looking tool for Claude to choose between. Claude Code defers tool schemas now, so
this is not mainly about context — it is about attack surface and wrong-tool picks. Connect
what you use; disconnect what you stopped using.

---

## 2. Accounts

- [ ] **Google Cloud** — create a project, attach a billing account.
      Note the **project id** and pick a region (e.g. `asia-southeast1`).
- [ ] **Firebase** — add Firebase to that same GCP project, enable **Google** as a sign-in
      provider. Create a **separate project for production** later; dev and prod must not share.
- [ ] **Neon** — create a project. Copy the **pooled** connection string.
- [ ] **Vercel** — sign in with GitHub and import this repository. Set the root directory to
      `frontend/`.

Cost note: Cloud Run scales to zero and Neon has a free tier, so an idle internal tool costs
approximately nothing. Enabling billing is required, not the same as spending.

---

## 3. Authorize the CLIs on your machine

Claude inherits whatever these grant, so run them as the account you want it acting as — a
least-privilege service account, not an org owner.

```bash
gcloud auth login
gcloud auth application-default login     # what the Cloud Run MCP server uses
gcloud config set project YOUR_PROJECT_ID

firebase login
npx vercel login                          # or use the Vercel plugin
```

- [ ] `gcloud auth application-default login` done — this one is what Claude actually uses

---

## 4. Grants Claude cannot make for you

- [ ] **Enable the APIs**: Cloud Run, Artifact Registry, Cloud Build, and
      `iamcredentials.googleapis.com` (Service Account Credentials).
- [ ] **Signed URLs need `signBlob`.** An attached Cloud Run service account has no private
      key, so signing goes through the IAM API. Grant the runtime service account
      `roles/iam.serviceAccountTokenCreator` **on itself**.
      Skip this and the app deploys perfectly, then fails on the first file upload.
- [ ] **Sheets profile only**: share the spreadsheet with the service account's email
      (Editor to write). Nothing else grants that access.

---

## 5. Secrets — you paste these, Claude never sees them

Names are declared in `.env.example`; values go in the platform. A variable must land in
**four** places or something breaks in exactly one environment:

`.env.example` (name only) → Vercel (per environment) → Cloud Run → `docs/DEPLOYMENT.md` (name only)

- [ ] Vercel: `VITE_API_BASE_URL`, `VITE_FIREBASE_*` — set **per environment**, and point
      Preview at dev resources, never production
- [ ] Cloud Run: `DATABASE_URL`, `FIREBASE_PROJECT_ID`, `GCS_BUCKET`, `CORS_ORIGINS`
- [ ] Production secrets in **Secret Manager**, not in a local `.env`

Every `VITE_*` value ships to the browser. Treat all of them as public.

---

## 6. Hand it back to Claude

Fill in `docs/DEPLOYMENT.md` — the platform table, the origins, and your preview-CORS choice.
Then:

> Read docs/SETUP.md and docs/DEPLOYMENT.md. Setup is done. Use the deploy skill to ship the
> backend to Cloud Run and the frontend to Vercel. Run the smoke test and report the evidence.

The `deploy` skill then handles preflight, migrations, both deploys, the smoke test and — if
needed — the rollback. It will stop and ask before anything destructive.

---

## If something fails

Ask Claude first; with the plugins installed it can read the actual logs rather than guess:

> The Cloud Run deploy failed. Read the service logs and tell me what happened.

Two failures worth recognising because they mislead:

- **App deploys fine, first upload 500s** → the `signBlob` grant in §4.
- **Preview site loads, every API call fails** → CORS. Vercel mints a unique origin per
  preview deployment, so a static allowlist cannot cover it. See the policy choice in
  `docs/DEPLOYMENT.md`.
