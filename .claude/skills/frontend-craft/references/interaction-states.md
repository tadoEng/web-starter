# Interaction states

For each state, the question is always the same: **what should the user understand, and what can
they do?**

## The full set

| State | Understand | Can do |
|---|---|---|
| **Loading** | Something is coming, roughly this shape | Wait, or cancel if slow |
| **Empty** | Nothing here, and why | The action that fills it |
| **Success** | It worked, and what changed | Continue, or undo |
| **Partial** | Some of it worked | Retry the failed part specifically |
| **Error** | What failed, whether it's their fault | Retry, fix input, or get help |
| **Disabled** | Why this is unavailable | The thing that would enable it |
| **Unauthorized** | They can't do this | Request access, or go somewhere they can |
| **Offline** | Connection lost, work preserved or not | Retry when back |

## Loading

- Skeletons shaped like the real content. A centred spinner on a full page tells you nothing and
  guarantees a layout jump.
- Reserve the space the content will occupy — layout shift is the most-noticed cheap failure.
- Under ~300ms, show nothing; a flash of skeleton is worse than a brief pause.
- Long operations need progress or at least a "this can take a minute" line.

## Empty

Distinguish three genuinely different cases — they are not interchangeable:

1. **Nothing yet** — first run. Teach and offer the primary action.
2. **Nothing matching** — filters applied. Offer to clear them, and say what was filtered.
3. **Nothing visible to you** — permissions. Say so; don't imply the data doesn't exist.

## Error

- Use the message from the API error contract. Never render an exception string.
- Distinguish *retryable* from *not*. A retry button on a 403 is a lie.
- Keep the user's input. Losing a filled form to a failed submit is unforgivable and common.
- Show the correlation ID on 5xx so support can join it to the logs.
- Errors belong next to what failed. A toast for a field error is the wrong altitude.

## Disabled

A disabled control with no explanation is a dead end. Either explain why (tooltip, adjacent
text), or don't render it at all. Never disable the primary action without saying what unlocks
it.

Also: disabled controls are often unreachable by keyboard and invisible to screen readers. If
the reason matters, prefer an enabled control that explains the problem on activation.

## Mutations

- Disable the submit for the duration — double-submit is a real bug, not a theoretical one.
- Confirm visibly. A silent success reads as a failure.
- Optimistic updates need a rollback path *and* a way to tell the user it rolled back. Without
  both, they're a bug wearing a performance costume.
- Destructive actions: confirm, name the thing being destroyed, and say whether it's reversible.

## Forms

- Validate on blur, not on every keystroke; re-validate on change once a field has errored.
- Server 422s map to fields, not to a toast.
- Submit with Enter. Escape closes the dialog. Both are expected and both are usually missing.
- Never clear a form on error.

## Testing states

Test the behaviour, not the markup: "submitting with an invalid email shows a field error", not
"the div has class text-red-500". Query by role and label — it keeps the accessibility floor
honest for free.

Minimum per feature: success path, error path, and any conditional rendering driven by role or
permission.
