# Page patterns

Patterns to adapt, **not templates to copy**. Each names the decisions the pattern forces.

## CRUD list

The workhorse. Usually over-designed.

```
Title                                   [ Primary action ]
Filters / search                        (only if they earn their place)
──────────────────────────────────────────────────────────────────────
Table or list
──────────────────────────────────────────────────────────────────────
Pagination
```

Decisions: which column is the identity column (leftmost, strongest)? What's the row action —
click-through or explicit control? Which columns survive on mobile? What does an empty list
teach? What is the max page size?

Avoid: burying the primary action below the table; filters occupying more space than results; a
card per row for a homogeneous list.

## Detail page

```
← Back to list
Entity name                             [ Primary action ] [ ⋯ ]
Status / key metadata (contextual, quiet)
──────────────────────────────────────────────────────────────────────
Primary content
Secondary sections — progressive disclosure
```

Decisions: what identifies this record at a glance? Which fields are primary vs. buried? Where
do destructive actions live (never adjacent to a common action)?

## Dashboard

The pattern most likely to become a card grid. Resist.

```
Title                                   Time range / scope
The one number or status that matters
──────────────────────────────────────────────────────────────────────
Main working surface — chart or table people actually use
──────────────────────────────────────────────────────────────────────
Supporting detail
```

Decisions: what single fact does the viewer need in the first two seconds? What will they do
next — and is that action present? Anything nobody acts on is decoration; cut it.

Avoid: eight equal KPI tiles with no ranking; sparklines with no scale; charts without a
takeaway.

## Form workflow

```
What this form is for (one line)
Fields, grouped, one column
──────────────────────────────────────────────────────────────────────
[ Cancel ]                              [ Submit ]
```

Decisions: single or multi-step? What is required vs. optional (mark optional, not required —
usually fewer marks)? What happens on server rejection? Can this be shorter?

One column beats two for almost every form. Labels above fields. Errors adjacent to the field,
plus a summary if the form is long.

## Settings

```
Section heading
  Setting name                    [ control ]
  One line of consequence
```

Decisions: what's the blast radius of each toggle, and does the copy say so? Destructive
settings go last, visually separated, with confirmation. Saves are immediate or explicit — pick
one and be consistent.

## Empty states

The most under-designed surface in most products. An empty state should:

1. Say what belongs here.
2. Say why it's empty (new? filtered? no permission?).
3. Offer the action that fills it.

"No results" fails all three. Distinguish *nothing yet* from *nothing matching your filter* —
they need different copy and different actions.

## Authentication

Minimal, centred, no navigation, one action. Show provider errors plainly. Never blame the user
for a server failure. Post-login, land somewhere useful, not a generic home.

## Marketing / landing

The one place decorative treatment is legitimate — but hierarchy still rules: one claim, one
proof, one action, above the fold. If a visitor can't say what this does after three seconds,
the hierarchy failed regardless of how it looks.
