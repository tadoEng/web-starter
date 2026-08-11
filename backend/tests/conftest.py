"""Test fixtures — chiefly, making the four-case authorization matrix cheap to write.

Every protected mutation must ship tests for: no token (401), wrong role (403), wrong owner
(403/404), correct (2xx). If that is tedious, it gets skipped — so it isn't.

    def test_only_admins_may_delete(admin_client, member_client, anon_client):
        assert anon_client.delete("/api/projects/p1").status_code == 401
        assert member_client.delete("/api/projects/p1").status_code == 403
        assert admin_client.delete("/api/projects/p1").status_code == 204

Note these override the dependency rather than minting real Firebase tokens: the unit under
test is *your* authorization logic, not Google's token verification.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.auth.deps import User, get_current_user
from app.main import app


def _user(uid: str, *roles: str) -> User:
    return User(id=uid, firebase_uid=uid, email=f"{uid}@example.test", roles=frozenset(roles))


@pytest.fixture
def anon_client() -> Iterator[TestClient]:
    """No credentials. Every protected route must answer 401."""
    app.dependency_overrides.pop(get_current_user, None)
    with TestClient(app) as c:
        yield c


def _client_as(user: User) -> Iterator[TestClient]:
    app.dependency_overrides[get_current_user] = lambda: user
    try:
        with TestClient(app) as c:
            yield c
    finally:
        app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def admin_client() -> Iterator[TestClient]:
    yield from _client_as(_user("admin-1", "admin"))


@pytest.fixture
def member_client() -> Iterator[TestClient]:
    """Authenticated, no elevated role — the 403 case."""
    yield from _client_as(_user("member-1"))


@pytest.fixture
def other_user_client() -> Iterator[TestClient]:
    """Authenticated, valid, but not the owner — the ownership case."""
    yield from _client_as(_user("other-1"))


@pytest.fixture
def as_user():
    """Ad-hoc identity: `with as_user('u1', 'reviewer') as client: ...`"""

    class _Ctx:
        def __init__(self, uid: str, *roles: str) -> None:
            self.user = _user(uid, *roles)

        def __enter__(self) -> TestClient:
            app.dependency_overrides[get_current_user] = lambda: self.user
            self.client = TestClient(app)
            return self.client.__enter__()

        def __exit__(self, *exc: object) -> None:
            self.client.__exit__(*exc)
            app.dependency_overrides.pop(get_current_user, None)

    return _Ctx
