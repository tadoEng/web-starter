# PRODUCT.md — [PRODUCT NAME]

Written **before** any code. If these questions can't be answered, the feature isn't ready to
build.

## Who is the user

[Specific role, not "users". What is their day like when this doesn't exist?]

## Primary transaction

[The one thing they come here to do. One sentence. If there are three, name the first one and
treat the rest as later.]

## Success state

[What is true, and visible, when the product works? How would we know from data?]

## Explicitly out of scope

[The list that stops scope creep. Being written here does not mean "never" — it means "not
what we are building now".]

- …

## Users and permissions

| Role | Can |
|---|---|
| [role] | [what] |

Anything not listed is denied. This table is the source for the backend authorization tests.

## Key entities

| Entity | Owns | Belongs to |
|---|---|---|
| [Thing] | [fields that matter] | [owner relationship] |

## Open questions

- [ ] …
