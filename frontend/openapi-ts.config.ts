import { defineConfig } from '@hey-api/openapi-ts';

/**
 * Generated-client configuration. Driven by scripts/generate-api-client, which sets
 * OPENAPI_SPEC (a temp file exported from FastAPI) and GENERATED_OUT.
 *
 * Why @hey-api/openapi-ts rather than openapi-typescript + openapi-fetch: openapi-typescript
 * emits types only, and its companion runtime client openapi-fetch entered maintenance mode
 * for 2026. Hey API generates the SDK, the types, the TanStack Query hooks and the Zod schemas
 * from one input — exactly the four things this stack already mandates.
 *
 * Install it EXACTLY, as a devDependency of frontend/ (not via npx — see the script):
 *   cd frontend && npm install --save-exact --save-dev @hey-api/openapi-ts
 * It is pre-1.0 and ships breaking changes in minor releases, so no caret.
 */
export default defineConfig({
  input: process.env.OPENAPI_SPEC ?? '../openapi.json',
  output: {
    // Absolute path supplied by scripts/generate-api-client. The fallback is relative to THIS
    // config file (frontend/), which is why the script always resolves to absolute first.
    path: process.env.GENERATED_OUT ?? 'src/generated/api-client',

    // No external formatter. Prettier's output varies by version, which would make the drift
    // gate in verify.sh fail for reasons unrelated to the API. `format` and `lint` are also
    // deprecated in favour of postProcess as of 0.99.
    postProcess: [],
  },
  plugins: [
    '@hey-api/client-fetch',
    '@hey-api/typescript',
    '@hey-api/sdk',

    // The stack mandates TanStack Query for server state — generate the hooks rather than
    // hand-writing a wrapper per endpoint.
    '@tanstack/react-query',

    // Request/response Zod schemas, so React Hook Form validates against the same shape the
    // backend declared instead of a hand-copied duplicate.
    'zod',
  ],
});
