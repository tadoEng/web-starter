"""Authentication and authorization dependencies.

The rule this file exists to make executable: **Firebase establishes identity; FastAPI decides
permission.** The browser's ID token proves who someone is and nothing else. Every question of
"may they" is answered here, server-side, with a test.

Usage in a route:

    @router.post("/projects")
    def create(user: CurrentUser, payload: ProjectCreate): ...

    @router.delete("/projects/{id}")
    def delete(user: Annotated[User, Depends(require_role("admin"))], ...): ...

Ownership is not a role — check it in the service against the loaded user, and return the
status your docs/SECURITY.md existence-leak policy specifies (403 or 404).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Annotated

import firebase_admin
from fastapi import Depends, Request
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials

from app.errors import AppError, Forbidden

logger = logging.getLogger(__name__)


def _ensure_firebase() -> None:
    """Initialise lazily, on first token verification.

    NOT at import time. Application Default Credentials do not exist in CI or in a plain unit
    test run, so importing app.main would raise before a single test executed — and tests
    override get_current_user anyway, so they never need Firebase at all. Deferring it keeps
    the import graph runnable everywhere and fails only where credentials are genuinely
    required.
    """
    if not firebase_admin._apps:  # pragma: no cover - one-time process init
        firebase_admin.initialize_app(credentials.ApplicationDefault())


class User:
    """The local user record. Firebase owns credentials; this owns roles and app state."""

    def __init__(self, id: str, firebase_uid: str, email: str, roles: frozenset[str]) -> None:
        self.id = id
        self.firebase_uid = firebase_uid
        self.email = email
        self.roles = roles

    def has_role(self, role: str) -> bool:
        return role in self.roles


class Unauthenticated(AppError):
    def __init__(self) -> None:
        super().__init__("unauthenticated", "Please sign in.", status_code=401)


class AuthUnavailable(AppError):
    """Identity service failed — NOT the user's fault.

    Collapsing this into 401 tells someone with a perfectly valid session to sign in again,
    which they cannot fix and which hides an outage behind a user-facing message. Firebase
    verification can fail because certificate retrieval failed, i.e. infrastructure.
    """

    def __init__(self) -> None:
        super().__init__(
            "authentication_unavailable",
            "Sign-in is temporarily unavailable. Please try again shortly.",
            status_code=503,
        )


def _bearer_token(request: Request) -> str:
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise Unauthenticated()
    return token


def get_current_user(request: Request) -> User:
    """Verify the Firebase ID token and load the local user.

    Never trust a user id from the request body or a query parameter — only this.
    """
    token = _bearer_token(request)
    _ensure_firebase()
    try:
        # check_revoked=False is deliberate: it costs a lookup per request and changes
        # semantics. Turn it on when sessions must die on password change / sign-out-everywhere,
        # and record that in docs/DECISIONS.md.
        claims = firebase_auth.verify_id_token(token, check_revoked=False)
    except firebase_auth.CertificateFetchError:
        # Infrastructure, not identity. Never tell a valid user to sign in again because
        # Google's certificate endpoint was unreachable.
        logger.exception("firebase_certificate_fetch_failed")
        raise AuthUnavailable() from None
    except (
        firebase_auth.InvalidIdTokenError,  # malformed, wrong audience/issuer, bad signature
        firebase_auth.ExpiredIdTokenError,
        firebase_auth.RevokedIdTokenError,
        firebase_auth.UserDisabledError,
        ValueError,  # firebase-admin raises this for some bad inputs
    ):
        # `from None`: the original can carry token material; never let it reach a traceback.
        raise Unauthenticated() from None

    uid = claims["uid"]
    # TODO: load (or create on first sight) the local users row and its roles.
    # The local row owns roles; Firebase custom claims are NOT the authority here, because
    # they are refreshed lazily on the client and can lag a revocation.
    return User(id=uid, firebase_uid=uid, email=claims.get("email", ""), roles=frozenset())


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: str) -> Callable[[User], User]:
    """Require any one of `roles`. Returns 403 when authenticated but not permitted."""

    def dependency(user: CurrentUser) -> User:
        if not any(user.has_role(r) for r in roles):
            raise Forbidden()
        return user

    return dependency


def require_owner(owner_id: str, user: User) -> None:
    """Call from services. Honour the existence-leak policy in docs/SECURITY.md."""
    if owner_id != user.id:
        raise Forbidden()
