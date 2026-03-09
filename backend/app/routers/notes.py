from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.database import get_db
from app.models import Note, Project
from app.routers.sessions import get_or_create_session
from app.schemas import NoteCreate, NoteUpdate, NoteResponse

router = APIRouter(prefix="/api/notes", tags=["notes"])


def _note_to_response(note: Note) -> dict:
    return {
        "id": note.id,
        "content": note.content,
        "project_id": note.project_id,
        "project_name": note.project.name if note.project else None,
        "session_id": note.session_id,
        "created_at": note.created_at,
        "updated_at": note.updated_at,
    }


@router.get("/", response_model=list[NoteResponse])
async def list_notes(
    project_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """List notes, optionally filtered by project_id. Newest first."""
    query = select(Note).options(joinedload(Note.project)).order_by(Note.created_at.desc())
    if project_id is not None:
        query = query.where(Note.project_id == project_id)

    result = await db.execute(query)
    notes = result.scalars().unique().all()
    return [_note_to_response(n) for n in notes]


@router.post("/", response_model=NoteResponse, status_code=201)
async def create_note(note: NoteCreate, db: AsyncSession = Depends(get_db)):
    """Create a note, auto-linked to today's session."""
    # Verify project exists
    project_result = await db.execute(select(Project).where(Project.id == note.project_id))
    project = project_result.scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")

    # Get or create today's session
    session = await get_or_create_session(db)

    db_note = Note(
        content=note.content,
        project_id=note.project_id,
        session_id=session.id,
    )
    db.add(db_note)
    await db.flush()
    await db.refresh(db_note)

    return {
        "id": db_note.id,
        "content": db_note.content,
        "project_id": db_note.project_id,
        "project_name": project.name,
        "session_id": db_note.session_id,
        "created_at": db_note.created_at,
        "updated_at": db_note.updated_at,
    }


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(note_id: int, note: NoteUpdate, db: AsyncSession = Depends(get_db)):
    """Update note content."""
    result = await db.execute(
        select(Note).options(joinedload(Note.project)).where(Note.id == note_id)
    )
    db_note = result.scalar_one_or_none()
    if db_note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")

    db_note.content = note.content
    await db.flush()
    await db.refresh(db_note)

    return _note_to_response(db_note)


@router.delete("/{note_id}")
async def delete_note(note_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a note."""
    result = await db.execute(select(Note).where(Note.id == note_id))
    db_note = result.scalar_one_or_none()
    if db_note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")

    await db.delete(db_note)
    await db.flush()
    return {"ok": True}
