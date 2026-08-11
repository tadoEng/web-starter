"""Error contract implementation — see docs/ARCHITECTURE.md.

Without these handlers FastAPI emits its own shapes (notably `{"detail": [...]}` for 422), so
the contract the frontend codes against is violated by default on the very first validation
error. Declaring the contract in a document is not the same as owning it.

Install in main.py:

    from app.errors import install_error_handlers
    install_error_handlers(app)
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

CORRELATION_HEADER = "X-Request-ID"

# Public messages for bare HTTPExceptions. Never derived from exc.detail — see the handler.
_STATUS_CODES = {
    400: "bad_request",
    401: "unauthenticated",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    413: "payload_too_large",
    429: "rate_limited",
}
_PUBLIC_MESSAGES = {
    400: "That request wasn't valid.",
    401: "Please sign in.",
    403: "You don't have access to that.",
    404: "That item no longer exists.",
    405: "That action isn't allowed here.",
    409: "That conflicts with the current state. Refresh and try again.",
    413: "That file is too large.",
    429: "Too many requests. Please wait a moment.",
}

# If you want a specific user-facing message, raise AppError (or a subclass) — it is the
# explicit, reviewed path. A bare HTTPException deliberately gets a generic message.


class AppError(Exception):
    """Raise this from services. The code is what the frontend switches on."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        detail: Any = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(message)


class NotFound(AppError):
    def __init__(self, code: str, message: str = "That item no longer exists.") -> None:
        super().__init__(code, message, status_code=404)


class Forbidden(AppError):
    def __init__(
        self, code: str = "forbidden", message: str = "You don't have access to that."
    ) -> None:
        super().__init__(code, message, status_code=403)


class Conflict(AppError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code, message, status_code=409)


def _body(code: str, message: str, detail: Any = None) -> dict[str, Any]:
    return {"code": code, "message": message, "detail": detail}


def _correlation_id(request: Request) -> str:
    existing = request.headers.get(CORRELATION_HEADER)
    return existing or str(uuid.uuid4())


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_body(exc.code, exc.message, exc.detail),
            headers={CORRELATION_HEADER: _correlation_id(request)},
        )

    @app.exception_handler(RequestValidationError)
    async def _validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Shape field errors so the frontend can map them straight onto form fields.
        fields = [
            {"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"]}
            for e in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_body("validation_failed", "Please check the highlighted fields.", fields),
            headers={CORRELATION_HEADER: _correlation_id(request)},
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """Bare HTTPExceptions still leave through the envelope — without leaking or breaking.

        Two things this must get right, both easy to get wrong:

        1. `exc.detail` is NOT safe to show a user. `raise HTTPException(500, detail=str(err))`
           is a thing developers write, and echoing it would make this "safe" handler the
           leak. We publish a fixed message per status and log the detail instead.
        2. `exc.headers` carries transport semantics — `WWW-Authenticate` on 401,
           `Retry-After` on 429. Replacing the headers wholesale would silently break auth
           and rate-limit clients, so we merge rather than overwrite.
        """
        cid = _correlation_id(request)
        code = _STATUS_CODES.get(exc.status_code, "error")
        message = _PUBLIC_MESSAGES.get(exc.status_code, "The request could not be completed.")

        # Do NOT log exc.detail. An earlier version did, which merely moved the leak from the
        # response body into Cloud Logging — still a secret in a place AGENTS.md forbids, and
        # arguably worse because logs are retained and widely readable. Arbitrary detail is
        # untrusted EVERYWHERE. Log only metadata we chose.
        logger.info(
            "http_exception",
            extra={
                "correlation_id": cid,
                "status": exc.status_code,
                "path": request.url.path,
                "detail_type": type(exc.detail).__name__,
            },
        )

        headers = dict(exc.headers or {})
        headers[CORRELATION_HEADER] = cid
        return JSONResponse(
            status_code=exc.status_code,
            content=_body(code, message),
            headers=headers,
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception) -> JSONResponse:
        # Log the detail against the correlation ID; return the ID and nothing else. The user
        # never sees an exception string, and support can still join the two.
        cid = _correlation_id(request)
        logger.exception("unhandled_error", extra={"correlation_id": cid, "path": request.url.path})
        return JSONResponse(
            status_code=500,
            content=_body("internal_error", f"Something went wrong. Reference: {cid}"),
            headers={CORRELATION_HEADER: cid},
        )
