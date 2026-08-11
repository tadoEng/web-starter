---
name: review
description: >
  Review this product's pending change before opening a PR — verification ladder plus the
  boundary checks that screenshots never catch. Use when asked to review, check work before a
  PR, or confirm a change is ready to ship.
---

# Pre-PR review

## 1. Run the ladder

```bash
./scripts/verify.sh
```

Report what actually ran. If a step failed or was skipped, say which and why — a green claim
without output is not evidence.

## 2. Ask what each test proves

For every new or changed test: **what property does this actually prove?** A test that only
demonstrates the code ran is not coverage. Name the behaviour that would break if someone
deleted the implementation — if you can't, the test is decorative.

## 3. Boundary review — separate from visual correctness

These are the failures a screenshot review never catches.

**Contract**
- Did `frontend/src/generated/` change? Is that change intended and reviewed?
- Any hand-written TypeScript DTO, or a raw `fetch()` to our own API? Both are defects.
- Every new route has an explicit `response_model`?

**Authorization**
- Every new mutation authorized server-side?
- Tests for all four cases: no token, wrong role, wrong owner, correct?
- Any client-side check being relied on as a control rather than as UX?

**Data**
- New queries bounded and paginated?
- Migration read line by line? Destructive changes logged in `docs/OPERATIONS.md`?
- Multi-step invariants inside one transaction?

**Input**
- New user input validated on the Pydantic model rather than ad hoc in a handler?
- Uploads size- and type-limited? Any user-supplied URL fetched server-side (SSRF)?
- Anything sensitive newly reaching the logs?

**Deployment**
- New env var? Then: `.env.example`, Vercel (all environments), Cloud Run, and
  `docs/DEPLOYMENT.md`. All four.
- Any secret value in a diff, a doc, or a `VITE_*` variable? `VITE_*` ships to the browser.

**Frontend**
- All five async states present on new surfaces?
- Keyboard reachable, labelled, visible focus, contrast?

## 4. Scope

- Does the diff do only what was asked? Unrelated cleanup makes review harder and bisects worse.
- Did an architectural boundary move without a `docs/DECISIONS.md` entry? That is the stop
  condition, and it should have been raised before implementation, not discovered here.

## 5. Report

Findings ranked by severity, each with the file, the concrete failure it causes, and the fix.
Say plainly if the change is not ready. "Looks good" without the checks above having been run
is not a review.
