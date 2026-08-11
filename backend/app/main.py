import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.projects import router as projects_router
from app.errors import install_error_handlers

app = FastAPI(title="Web Product Guardrails — reference slice", version="0.1.0")

install_error_handlers(app)

# Exact origins for local and production. Preview needs allow_origin_regex — see
# docs/DEPLOYMENT.md for the policy this project chose.
_origins = [o for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",") if o]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects_router)


@app.get("/healthz", operation_id="healthz")
def healthz() -> dict[str, str]:
    """Liveness + which code is actually running."""
    return {"status": "ok", "build": os.getenv("BUILD_SHA", "dev")}
