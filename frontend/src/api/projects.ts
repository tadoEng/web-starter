/**
 * The only door to our own API. Everything here is built on the generated client — no
 * hand-written DTOs, no raw fetch(). scripts/check_guardrails.py enforces both.
 */
import { useQuery } from '@tanstack/react-query';

import { listProjectsOptions } from '../generated/api-client/@tanstack/react-query.gen';
import type { ProjectRead } from '../generated/api-client/types.gen';
import { zProjectCreate } from '../generated/api-client/zod.gen';

export type { ProjectRead };

export function useProjects() {
  return useQuery(listProjectsOptions());
}

/**
 * Form validation reuses the GENERATED Zod schema. Presentation-only constraints are added by
 * refining it — never by hand-copying the fields, which is the duplication Zod generation
 * exists to prevent.
 */
export const newProjectSchema = zProjectCreate.refine(
  (v) => v.name.trim().length > 0,
  { message: 'Give the project a name.', path: ['name'] },
);
