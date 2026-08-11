"""The four-case authorization matrix, per AGENTS.md rule 2.

Every protected mutation ships with: no token (401), wrong role (403), wrong owner (403/404),
correct (2xx). conftest.py provides the clients so this stays cheap enough that nobody skips it.
"""


def test_list_is_public_in_this_product(anon_client):
    assert anon_client.get("/api/projects").status_code == 200


def test_create_requires_authentication(anon_client):
    r = anon_client.post("/api/projects", json={"name": "X"})
    assert r.status_code == 401
    assert r.json()["code"] == "unauthenticated"


def test_create_succeeds_for_authenticated_user(member_client):
    r = member_client.post("/api/projects", json={"name": "New"})
    assert r.status_code == 201
    assert r.json()["owner_id"] == "member-1"


def test_delete_denied_without_token(anon_client):
    assert anon_client.delete("/api/projects/p-001").status_code == 401


def test_delete_denied_for_wrong_role(member_client):
    r = member_client.delete("/api/projects/p-001")
    assert r.status_code == 403
    assert r.json()["code"] == "forbidden"


def test_delete_denied_for_wrong_owner(as_user):
    """Correct role, wrong owner — the case a role check alone would wrongly allow."""
    with as_user("not-the-owner", "admin") as client:
        assert client.delete("/api/projects/p-001").status_code == 403


def test_delete_succeeds_for_owning_admin(as_user):
    with as_user("demo-owner", "admin") as client:
        assert client.delete("/api/projects/p-001").status_code == 204


def test_validation_error_uses_the_envelope(member_client):
    r = member_client.post("/api/projects", json={"name": ""})
    assert r.status_code == 422
    body = r.json()
    assert set(body) == {"code", "message", "detail"}
    assert body["detail"][0]["field"] == "name"


def test_missing_project_uses_the_envelope(anon_client):
    r = anon_client.get("/api/projects/nope")
    assert r.status_code == 404
    assert r.json()["code"] == "project_not_found"
