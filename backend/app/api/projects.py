from typing import Annotated

from fastapi import APIRouter, Depends

from app.auth.deps import CurrentUser, User, require_role
from app.schemas.project import ProjectCreate, ProjectList, ProjectRead
from app.services import projects as svc

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=ProjectList, operation_id="listProjects")
def list_projects() -> ProjectList:
    items = svc.list_projects()
    return ProjectList(items=items, total=len(items))


@router.get("/{project_id}", response_model=ProjectRead, operation_id="getProject")
def get_project(project_id: str) -> ProjectRead:
    return svc.get_project(project_id)


@router.post("", response_model=ProjectRead, status_code=201, operation_id="createProject")
def create_project(payload: ProjectCreate, user: CurrentUser) -> ProjectRead:
    return svc.create_project(payload, user)


@router.delete("/{project_id}", status_code=204, operation_id="deleteProject")
def delete_project(
    project_id: str,
    user: Annotated[User, Depends(require_role("admin"))],
) -> None:
    """Admin role AND ownership — both checked server-side, both tested."""
    svc.delete_project(project_id, user)
