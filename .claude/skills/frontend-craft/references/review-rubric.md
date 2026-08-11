# Review rubric

Judge the **rendered page**, not the source. Work top to bottom; stop and fix P0s before
considering anything below.

## P0 — broken

- [ ] Every interactive element reachable and operable by keyboard
- [ ] Visible focus indicator everywhere (no `outline: none` without a replacement)
- [ ] Body text ≥ 4.5:1, large text and meaningful boundaries ≥ 3:1
- [ ] Usable at 375px — no horizontal page scroll, no clipped controls
- [ ] Dialogs trap focus, close on Escape, return focus to the trigger
- [ ] No meaning conveyed by colour alone
- [ ] Every async surface has a loading, empty and error state that actually renders
- [ ] Destructive actions are confirmed and not adjacent to routine ones

## P1 — hierarchy and navigation

- [ ] Within two seconds, is it obvious what this page is for?
- [ ] Is there exactly one primary action, and is it visually primary?
- [ ] Does the eye land on the most important thing first — or on the biggest box?
- [ ] Is contextual information subordinate rather than competing?
- [ ] Can the user tell where they are and how to get back?
- [ ] Does the empty state teach, or just say "no data"?
- [ ] Long titles, null optional fields, forty rows, one row — all still legible?

## P2 — system consistency

Count, on the rendered page:

- [ ] Border radii in use — should be 1, at most 2
- [ ] Shadow depths in use — should be 0 or 1
- [ ] Font sizes in use — should be within the scale
- [ ] Grey values in use — should be from the palette
- [ ] Spacing values off the scale — should be zero
- [ ] Accent colours — should be 1, plus semantics used semantically

A count above these is the finding; you don't need a subjective argument.

- [ ] Are cards used for genuinely separable entities, or as a default container?
- [ ] Is space doing the grouping, or are separators compensating?

## P3 — polish

- [ ] Does any motion explain a transition, relationship, feedback or continuity?
- [ ] Is `prefers-reduced-motion` respected?
- [ ] Is micro-copy specific ("Delete 3 projects") rather than generic ("Are you sure?")
- [ ] Optical alignment where mathematical alignment looks wrong
- [ ] Consistent tone across labels, buttons and errors

## Evidence checklist

Before claiming done:

- [ ] Rendered in a real browser, not reasoned about from source
- [ ] Desktop screenshot attached
- [ ] Mobile screenshot attached
- [ ] At least one non-happy state rendered and shown
- [ ] Seeded/representative data used, not an empty database
- [ ] Anything you could **not** verify is stated explicitly

## The question to end on

> If a stranger opened this page cold, what would they think it was for, and what would they do
> next?

If you can't answer confidently from the screenshot, the hierarchy isn't finished — regardless
of how clean the code is.
