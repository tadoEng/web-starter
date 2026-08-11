#!/usr/bin/env python3
"""Architecture rules a linter can't express well. Rung 0 of scripts/verify.sh.

WHY THIS EXISTS
Three of these rules lived in eslint.config.js as no-restricted-globals /
no-restricted-imports / no-restricted-syntax. Moving the frontend to oxlint for speed meant
no-restricted-syntax was no longer natively available — so "no secrets in the bundle" would
have been silently deleted by a *tooling* change. Guardrails must survive toolchain swaps, so
it moved somewhere that genuinely owns it. A text scan is also stronger than the AST selector
was: it sees .env files, JSON fixtures and comments, which an ESLint TS selector never would.

WHY PYTHON AND NOT RIPGREP
An earlier version required ripgrep. It could not be tested on the authoring machine (rg was a
shell function, not a binary), and shipping an unexercised mechanism is the exact failure this
package exists to prevent. At this repo's size the Rust speed win is unmeasurable — this runs
in milliseconds — and one tested implementation beats two that can drift. Rust tooling is used
where it does heavy lifting: uv, ruff, ty, oxlint.

Scope is `git ls-files`, so it checks what is actually committed rather than rediscovering
every vendored certificate in .venv/.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = ("node_modules/", ".venv/", "dist/", "generated/", "playwright-report/")
SKIP_SUFFIX = (".lock", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".woff", ".woff2", ".pdf")

TS = (".ts", ".tsx")


class Check:
    def __init__(self, title: str, fix: str) -> None:
        self.title, self.fix, self.hits = title, fix, []

    def add(self, path: str, lineno: int, line: str) -> None:
        self.hits.append(f"{path}:{lineno}: {line.strip()[:120]}")


def tracked_files() -> list[str]:
    try:
        out = subprocess.run(
            # --others --exclude-standard adds untracked-but-not-ignored files. Without
            # them a newly written violation is invisible until it is staged, which is the
            # exact moment the check is meant to fire.
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        # Not a git repo yet (first scaffold) — fall back to walking the tree.
        return [
            str(p.relative_to(ROOT)).replace("\\", "/")
            for p in ROOT.rglob("*")
            if p.is_file()
        ]
    return [p for p in out.splitlines() if p]


def main() -> int:
    raw_fetch = Check(
        "Raw fetch() — use the generated client (AGENTS.md rule 1)",
        "The generated SDK is the only door to our own API.",
    )
    internals = Check(
        "Importing generated internals — import the SDK, types or queries instead",
        "Reaching into core/ or client/ means reaching around the contract.",
    )
    vite_secret = Check(
        "Secret-shaped VITE_ variable — everything in the bundle is public",
        "Move it to the backend. VITE_* values ship to every browser.",
    )
    committed = Check(
        "Possible secret in a tracked file",
        "Rotate it, then remove it from history — deleting the line is not enough.",
    )
    drops: list[str] = []

    # A bare `_KEY` suffix is deliberately NOT matched: VITE_FIREBASE_API_KEY is public by
    # design, and flagging it would fail every fresh scaffold on day one.
    re_vite = re.compile(r"VITE_[A-Z0-9_]*(SECRET|PRIVATE|PASSWORD|CREDENTIAL|_TOKEN|ACCESS_KEY|API_SECRET)")
    re_fetch = re.compile(r"\bfetch\s*\(")
    re_internals = re.compile(r"""from\s+['"].*generated/api-client/(core|client)/""")
    re_secret = re.compile(
        r"(BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|AIza[0-9A-Za-z_-]{35}|sk-[A-Za-z0-9]{32,})"
    )
    re_drop = re.compile(r"op\.(drop_column|drop_table)")

    for rel in tracked_files():
        if any(s in rel for s in SKIP_DIRS) or rel.endswith(SKIP_SUFFIX):
            continue
        try:
            text = (ROOT / rel).read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError, FileNotFoundError):
            continue

        in_frontend_src = rel.startswith("frontend/src/")
        is_ts = rel.endswith(TS)
        in_block = False

        for i, raw in enumerate(text.splitlines(), 1):
            # Strip comments before matching, preserving line numbers. A `fetch()` inside a
            # docblock is documentation; flagging it is a false positive, and false positives
            # are how a check gets switched off.
            line = raw
            if is_ts or rel.endswith(".py"):
                if in_block:
                    end = line.find("*/")
                    if end == -1:
                        continue
                    line, in_block = line[end + 2 :], False
                start = line.find("/*")
                if start != -1:
                    end = line.find("*/", start + 2)
                    if end == -1:
                        line, in_block = line[:start], True
                    else:
                        line = line[:start] + line[end + 2 :]
                stripped = line.lstrip()
                if stripped.startswith(("//", "#", "*")):
                    continue
                if "//" in line:
                    line = line[: line.index("//")]
            if in_frontend_src and is_ts:
                if re_fetch.search(line):
                    raw_fetch.add(rel, i, line)
                if re_internals.search(line):
                    internals.add(rel, i, line)
            if re_vite.search(line):
                vite_secret.add(rel, i, line)
            if re_secret.search(line):
                committed.add(rel, i, line)
            if rel.startswith("backend/migrations/") and re_drop.search(line):
                drops.append(f"{rel}:{i}")

    checks = [raw_fetch, internals, vite_secret, committed]

    # Destructive migrations need a rollback note; only a finding if the log is absent.
    if drops:
        ops = ROOT / "docs" / "OPERATIONS.md"
        if not (ops.exists() and "Destructive migration log" in ops.read_text(encoding="utf-8")):
            c = Check(
                "Destructive migration with no entry in docs/OPERATIONS.md",
                "Record what data is lost, whether it is recoverable, and the rollback.",
            )
            c.hits = drops
            checks.append(c)

    failed = [c for c in checks if c.hits]
    for c in failed:
        print(f"\033[1;31mX {c.title}\033[0m")
        for h in c.hits[:20]:
            print(f"    {h}")
        if len(c.hits) > 20:
            print(f"    ... and {len(c.hits) - 20} more")
        print(f"    -> {c.fix}\n")

    if failed:
        return 1
    print("\033[1;32mOK Architecture guardrails clean\033[0m")
    return 0


if __name__ == "__main__":
    sys.exit(main())
