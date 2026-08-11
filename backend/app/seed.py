"""Deterministic demo data — invoked by scripts/seed-demo-data.

Why this exists: an empty database renders an empty UI, and an empty UI proves nothing about
how a design handles real content. Without a fixed dataset, visual review drifts — different
records each run, screenshots that can't be compared.

The dataset deliberately includes the cases that break layouts. When you add a field, add a row
that leaves it empty and a row that overflows it.
"""

from __future__ import annotations

import argparse

# Fixed seed: the same rows every time, so two screenshots are comparable.
DEMO_USERS = [
    {"id": "demo-owner", "email": "owner@example.test", "roles": ["admin"]},
    {"id": "demo-member", "email": "member@example.test", "roles": []},
]

DEMO_PROJECTS = [
    # 1. the normal case
    {
        "id": "p-001",
        "name": "Apollo",
        "description": "Standard project.",
        "status": "active",
        "owner_id": "demo-owner",
    },
    # 2. long title — tests truncation, wrapping, and table column behaviour
    {
        "id": "p-002",
        "name": "Quarterly infrastructure migration and vendor consolidation programme, phase two",
        "description": "Long name on purpose.",
        "status": "active",
        "owner_id": "demo-owner",
    },
    # 3. empty optional fields — tests null rendering rather than a lucky non-null
    {
        "id": "p-003",
        "name": "Minimal",
        "description": None,
        "status": "draft",
        "owner_id": "demo-owner",
    },
    # 4. one row per status — tests badge/state variety
    {
        "id": "p-004",
        "name": "Archived work",
        "description": "Done.",
        "status": "archived",
        "owner_id": "demo-owner",
    },
    {
        "id": "p-005",
        "name": "Blocked work",
        "description": "Waiting on vendor.",
        "status": "blocked",
        "owner_id": "demo-owner",
    },
    # 5. owned by someone else — tests permission-dependent UI
    {
        "id": "p-006",
        "name": "Someone else's project",
        "description": "Not yours.",
        "status": "active",
        "owner_id": "demo-member",
    },
]

# 6. enough rows to paginate
DEMO_PROJECTS += [
    {
        "id": f"p-{i:03d}",
        "name": f"Project {i}",
        "description": "Filler for pagination.",
        "status": "active",
        "owner_id": "demo-owner",
    }
    for i in range(7, 40)
]


def upsert_all(target: str) -> int:
    """Write the demo rows. Returns the number of rows written.

    THIS IS THE ADAPTER YOU MUST IMPLEMENT. It is deliberately not a stub that prints and
    exits 0 — an earlier version did exactly that, and `seed-demo-data` cheerfully reported
    "Seeded." while writing nothing. A seeder that observes its own intention rather than the
    database is the same defect class this package exists to catch.

    `target` is a database URL on the Postgres profile, or a spreadsheet id on the Sheets
    profile — scripts/seed-demo-data supplies whichever this repo uses. Implement against it
    DIRECTLY. Do NOT import the app's shared session or SHEET_ID: those point at production,
    which is the safety property the caller just enforced.

        from sqlalchemy import create_engine, delete, select
        from sqlalchemy.orm import Session
        from app.models import Project, User

        engine = create_engine(database_url)
        with Session(engine) as s, s.begin():
            s.execute(delete(Project))          # demo rows only, never a prod-shaped delete
            s.add_all(Project(**p) for p in DEMO_PROJECTS)
            s.add_all(User(**u) for u in DEMO_USERS)
        with Session(engine) as s:
            return s.scalar(select(func.count()).select_from(Project)) or 0

    Idempotency is a requirement, not a nicety: running twice must leave identical rows, or
    two screenshots taken on different days aren't comparable. tests/test_seed.py enforces it.
    """
    raise NotImplementedError(
        "seed adapter not implemented: fill in app/seed.py::upsert_all against your models. "
        "It must write DEMO_USERS/DEMO_PROJECTS idempotently and return the row count."
    )


def seed(target: str) -> int:
    """Seed the database named explicitly by the caller, and verify rows landed.

    The target is a required ARGUMENT, never read from the ambient DATABASE_URL or SHEET_ID.
    That is the safety property: this module cannot write to production unless someone
    deliberately hands it a production target, and scripts/seed-demo-data refuses to source one.
    """
    if not target:
        raise SystemExit("refusing to seed: no target supplied")

    written = upsert_all(target)

    # Observe the resource, not the intention. Reporting success without counting rows is how
    # an inert seeder survives.
    expected = len(DEMO_PROJECTS)
    if written < expected:
        raise SystemExit(f"seed wrote {written} rows, expected at least {expected}")

    # ASCII only in program output: a non-UTF-8 console (Windows cp1252) raises
    # UnicodeEncodeError and the script would die on its success path.
    label = target.split("@")[-1][:40]  # never print credentials
    print(f"seeded {written} rows ({len(DEMO_USERS)} users) -> {label}")
    return written


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed deterministic demo data.")
    parser.add_argument(
        "--target", required=True, help="Demo database URL or sheet id. Never production."
    )
    try:
        seed(parser.parse_args().target)
    except NotImplementedError as exc:
        raise SystemExit(f"error: {exc}") from exc
