"""The seeder must observe the database, not its own intention.

An earlier version of app/seed.py printed "would seed ..." and returned; scripts/seed-demo-data
then printed "Seeded." and exited 0. Everything looked operational and nothing was written.
These tests exist so that cannot recur silently.

Skipped when DEMO_DATABASE_URL is unset — there is no database to observe. But if a demo
database IS configured, an inert seeder is a failure, not a skip.
"""

from __future__ import annotations

import os

import pytest

from app import seed as seed_mod

DEMO_URL = os.getenv("DEMO_DATABASE_URL") or os.getenv("DEMO_SHEET_ID")

pytestmark = pytest.mark.skipif(
    not DEMO_URL, reason="no DEMO_DATABASE_URL / DEMO_SHEET_ID — no demo store to verify against"
)


def _count_projects(database_url: str) -> int:
    """Count rows independently of the seeder, so the test observes the resource."""
    from app.models import Project  # type: ignore[attr-defined]
    from sqlalchemy import create_engine, func, select

    engine = create_engine(database_url)
    with engine.connect() as conn:
        return conn.execute(select(func.count()).select_from(Project.__table__)).scalar_one()


def test_seed_adapter_is_implemented():
    """A NotImplementedError here means the scaffold is not finished — that is the message."""
    assert DEMO_URL
    try:
        seed_mod.seed(DEMO_URL)
    except NotImplementedError as exc:
        pytest.fail(f"seed adapter is inert: {exc}")


def test_seed_writes_the_expected_rows():
    assert DEMO_URL
    seed_mod.seed(DEMO_URL)
    assert _count_projects(DEMO_URL) == len(seed_mod.DEMO_PROJECTS), (
        "row count does not match DEMO_PROJECTS — the seeder reported success without writing"
    )


def test_seed_is_idempotent():
    """Two runs must leave identical rows, or screenshots from different days aren't comparable."""
    assert DEMO_URL
    seed_mod.seed(DEMO_URL)
    first = _count_projects(DEMO_URL)
    seed_mod.seed(DEMO_URL)
    second = _count_projects(DEMO_URL)
    assert first == second, f"re-seeding changed row count {first} -> {second} (duplicates?)"


def test_dataset_still_covers_the_layout_breaking_cases():
    """The dataset's value is the awkward rows. Guard them against a well-meaning tidy-up."""
    projects = seed_mod.DEMO_PROJECTS
    assert any(len(p["name"]) > 60 for p in projects), "no long-title row — truncation untested"
    assert any(p["description"] is None for p in projects), (
        "no null optional — null rendering untested"
    )
    assert len({p["status"] for p in projects}) >= 3, "too few statuses — badge variety untested"
    assert len({p["owner_id"] for p in projects}) >= 2, (
        "single owner — permission-dependent UI untested"
    )
    assert len(projects) >= 25, "too few rows — pagination untested"


def test_seeder_refuses_an_empty_url():
    with pytest.raises(SystemExit):
        seed_mod.seed("")
