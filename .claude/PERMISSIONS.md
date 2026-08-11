# Permission rules — what `settings.json` does and does not own

`settings.json` can't hold comments, so the reasoning lives here. Read this before editing it.

## What these rules are for

They are **accident guards, not a security boundary.** The agent is a well-intentioned actor
that can make mistakes, not an adversary trying to defeat you. These rules stop the plausible
wrong move — a deploy nobody asked for, a `downgrade` reflex, a force-push — at the moment it
would happen.

They are **not** a sandbox. Do not reason as though they are.

## The three known holes

Be explicit about these rather than trusting the file more than it deserves.

**1. `Read()` denial does not govern Bash.** Denying `Read(./.env)` stops the Read tool. It does
not stop `cat .env`, which Claude treats as an ordinary read-only command. Shell quoting makes a
complete Bash denylist impossible — `cat .en''v`, `head`, `xxd`, `python -c "open('.env')"` all
reach the same bytes.

*The real fix is not a better pattern.* Don't keep production secrets on a development machine.
Local `.env` holds dev credentials pointing at a Neon branch and the dev Firebase project;
production values live in Secret Manager and Vercel's env store and never touch a laptop. Then
a leaked local read is a non-event. That is a property the architecture can own; the permission
file can't.

**2. Bash patterns are prefix-and-glob, so flag order matters.** `Bash(git push --force:*)` only
matches when `--force` comes immediately after `git push` — `git push origin main --force`
sails past it. The rules above use `*` globs to catch flags in any position, but treat this as
best-effort: `git config` aliases and env vars route around any of it.

**3. MCP tools are not Bash and obey none of the Bash rules.** This is the one that actually
bit this template. `Bash(gcloud run deploy:*)` gates the CLI; it says nothing about
`mcp__cloud-run__deploy-local-folder`, which does the same thing through a different door. MCP
tools need their own rules, by their own names.

## Auditing MCP tools when you add an integration

The rules above cover `cloud-run` because that's the one server this repo ships in `.mcp.json`.
Vercel, Neon, Firebase and GitHub arrive as **plugins**, and their tool names depend on the
plugin — so this file cannot pre-declare them honestly.

When you install one:

1. Run `/mcp` in Claude Code to list the server's actual tool names.
2. Add every **write** tool to `ask` — deploys, promotions, env-var writes, branch deletion,
   user mutation, rule publication.
3. Add anything the product never needs to `deny`. Project or account creation is the obvious
   one; `mcp__cloud-run__create-project` is denied above precisely because it creates a GCP
   project *and attaches a billing account*.
4. Leave read tools in `allow` so the agent can actually diagnose things without prompting you
   every thirty seconds — which is the failure mode that makes people turn permissions off
   entirely.

## Why `enableAllProjectMcpServers` is false

Committing `.mcp.json` should propose tooling, not grant it. Each person approves the servers on
their own machine. Flipping this to `true` means a future edit to `.mcp.json` silently arms a
new server for everyone on next pull.

## Adding a new env file

The deny list enumerates secret files by name rather than using `.env.*`, because that glob also
matches `.env.example` — the one env file the agent is *required* to read and keep updated. If
you add `.env.staging`, add it to the deny list too.
