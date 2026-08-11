# web-product-guardrails — reference slice

The vertical slice the `web-product-guardrails` skill prescribes, built to prove the
verification system actually works end to end on a fresh checkout.

One resource (`Project`) → Pydantic schemas → FastAPI routes with real authorization →
generated TypeScript client (SDK + types + TanStack Query + Zod) → one React page with all
five async states.

```bash
just verify     # or ./scripts/verify.sh
```

Existence is the point: the CI run on this repo is the release gate for the skill's v1 tag.
