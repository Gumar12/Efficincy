from pydantic import BaseModel, ConfigDict
from datetime import datetime, date


class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    color: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    color: str | None = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    color: str | None
    created_at: datetime
    notes_count: int = 0
    last_note_at: datetime | None = None
    is_selected_today: bool = False


class NoteCreate(BaseModel):
    content: str
    project_id: int


class NoteUpdate(BaseModel):
    content: str


class NoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    project_id: int
    project_name: str | None = None
    session_id: int | None
    created_at: datetime
    updated_at: datetime | None


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    date: date
    started_at: datetime
