# Visual principles

Not a theme. A default character to work from, and the reasoning so you can depart from it
deliberately rather than by accident.

## Typography carries hierarchy, not boxes

The most common generic-UI failure is using containers to express importance. Boxes make
everything look equally weighted; type does the job better and quieter.

- Establish a scale and stay on it. Four to six sizes is plenty.
- Weight and colour separate levels as much as size does. A 14px medium in near-black outranks a
  16px regular in grey.
- Line length 60–75 characters for prose. Long lines are the most common readability failure in
  a wide dashboard.
- Line height rises as text shrinks, falls as it grows. Headings can be tight; body cannot.
- Numbers in tables: tabular figures, right-aligned when comparable.

If a heading needs a border, a background, an icon and a badge to read as a heading, it isn't
one.

## Space is the primary grouping tool

Proximity groups. Separators are a last resort — they add ink to say what space already said.

- Use one spacing scale (e.g. 4/8/12/16/24/32/48/64). Never an arbitrary `13px`.
- Space *between* groups must clearly exceed space *within* a group. If they're similar, the
  grouping reads as noise.
- Whitespace is not wasted space. Density without hierarchy is the harder failure to fix.

## Surfaces, not decoration

- Neutral surfaces. Let content carry the colour.
- One elevation step is usually enough — a page and things sitting on it.
- Shadows communicate elevation, not prettiness. If nothing is floating, nothing needs a shadow.
- Radius: pick one, maybe two (a small for inputs, a larger for containers). Three radii on one
  page reads as inconsistency even to people who can't name why.
- Borders: prefer a single low-contrast hairline over a heavy outline. If the border is doing
  the grouping work, try space first.

## One accent

Pick one accent colour and use it for the primary action and genuine emphasis. When everything
is accented, nothing is.

- Semantic colours (success/warning/danger) are exceptions and should be used *only* semantically.
- Never encode meaning by colour alone — pair with text, icon or position.
- Contrast: 4.5:1 body text, 3:1 large text and meaningful UI boundaries. Check the greys; a
  "subtle" secondary text is the usual violation.

## Cards, used properly

A card is a container for something **separable** — an entity you could open, act on, or move.

Not a card: a number with a label. A section of a form. A paragraph. A row in a list of five.

The "14 cards" dashboard happens when card is used as the default container for anything that
needs a boundary. Try: a heading, some space, and the content.

## Density is a decision

Different surfaces want different densities. A data table wants tighter rhythm than a settings
page. Decide per surface and hold it — don't mix an airy hero with a cramped table beneath it
and call it one page.

## Empty, then full

Design the empty state and the overflowing state before the comfortable middle. The middle looks
fine in almost any design; the ends are where layouts fail — a 90-character title, a null
optional field, forty rows, one row, zero rows.

## Departing from this

All of the above yields to the product's own design system, a brand, or an explicit direction
from the user. When you depart, say which principle and why — "denser than default because this
is an operator console used all day" is a good reason. Silence is not.
