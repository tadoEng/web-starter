from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None


class ProjectRead(BaseModel):
    id: str
    name: str
    description: str | None = None
    status: str
    owner_id: str


class ProjectList(BaseModel):
    items: list[ProjectRead]
    total: int
