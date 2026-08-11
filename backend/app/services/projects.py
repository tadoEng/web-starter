"""Business logic. Routes stay thin; this is the testable seam."""

from __future__ import annotations

from app.auth.deps import User, require_owner
from app.errors import NotFound
from app.schemas.project import ProjectCreate, ProjectRead

# In-memory for the reference slice. A real product binds a SQLAlchemy session here.
_STORE: dict[str, ProjectRead] = {
    "p-001": ProjectRead(
        id="p-001",
        name="Apollo",
        description="Standard project.",
        status="active",
        owner_id="demo-owner",
    ),
    "p-006": ProjectRead(
        id="p-006",
        name="Someone else's project",
        description="Not yours.",
        status="active",
        owner_id="demo-member",
    ),
}


def list_projects() -> list[ProjectRead]:
    return list(_STORE.values())


def get_project(project_id: str) -> ProjectRead:
    try:
        return _STORE[project_id]
    except KeyError:
        raise NotFound("project_not_found", "That project no longer exists.") from None


def create_project(payload: ProjectCreate, user: User) -> ProjectRead:
    new_id = f"p-{len(_STORE) + 100:03d}"
    project = ProjectRead(
        id=new_id,
        name=payload.name,
        description=payload.description,
        status="draft",
        owner_id=user.id,
    )
    _STORE[new_id] = project
    return project


def delete_project(project_id: str, user: User) -> None:
    """Ownership is not a role — it is checked here, against the loaded user."""
    project = get_project(project_id)
    require_owner(project.owner_id, user)
    del _STORE[project_id]
