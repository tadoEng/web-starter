# CLAUDE.md

@AGENTS.md

## Claude-specific notes

- Project procedures live in `.claude/skills/` — use them rather than improvising a workflow.
- Run `./scripts/verify.sh` and review the output before opening a PR. Report what actually
  ran; if a step was skipped, say which and why.
- For UI work, verify in the browser and attach a screenshot — visual claims need evidence.
- The stop condition in `AGENTS.md` is real. Propose boundary changes; don't ship them inside
  a feature PR.
