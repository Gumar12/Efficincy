from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Project, Note, DailySelection
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _build_project_response(project: Project, notes_count: int, last_note_at, is_selected: bool) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "color": project.color,
        "created_at": project.created_at,
        "notes_count": notes_count or 0,
        "last_note_at": last_note_at,
        "is_selected_today": is_selected,
    }


@router.get("/selected-today", response_model=list[ProjectResponse])
async def get_selected_today(db: AsyncSession = Depends(get_db)):
    """Get projects selected for today."""
    today = date.today()

    # Subqueries for aggregation
    notes_count_sq = (
        select(Note.project_id, func.count(Note.id).label("cnt"), func.max(Note.created_at).label("last_at"))
        .group_by(Note.project_id)
        .subquery()
    )

    selection_sq = (
        select(DailySelection.project_id)
        .where(DailySelection.date == today)
        .subquery()
    )

    result = await db.execute(
        select(Project, notes_count_sq.c.cnt, notes_count_sq.c.last_at)
        .outerjoin(notes_count_sq, Project.id == notes_count_sq.c.project_id)
        .where(Project.id.in_(select(selection_sq.c.project_id)))
        .order_by(Project.created_at.desc())
    )

    rows = result.all()
    return [_build_project_response(row[0], row[1], row[2], True) for row in rows]


@router.get("/", response_model=list[ProjectResponse])
async def list_projects(db: AsyncSession = Depends(get_db)):
    """List all projects with notes count, last note date, and today's selection status."""
    today = date.today()

    # Subquery: notes count and last note date per project
    notes_count_sq = (
        select(Note.project_id, func.count(Note.id).label("cnt"), func.max(Note.created_at).label("last_at"))
        .group_by(Note.project_id)
        .subquery()
    )

    # Subquery: selected project IDs for today
    selection_sq = (
        select(DailySelection.project_id)
        .where(DailySelection.date == today)
        .subquery()
    )

    result = await db.execute(
        select(
            Project,
            notes_count_sq.c.cnt,
            notes_count_sq.c.last_at,
            selection_sq.c.project_id.isnot(None).label("is_selected"),
        )
        .outerjoin(notes_count_sq, Project.id == notes_count_sq.c.project_id)
        .outerjoin(selection_sq, Project.id == selection_sq.c.project_id)
        .order_by(Project.created_at.desc())
    )

    rows = result.all()
    return [_build_project_response(row[0], row[1], row[2], bool(row[3])) for row in rows]


@router.post("/", response_model=ProjectResponse, status_code=201)
async def create_project(project: ProjectCreate, db: AsyncSession = Depends(get_db)):
    """Create a new project."""
    db_project = Project(
        name=project.name,
        description=project.description,
        color=project.color,
    )
    db.add(db_project)
    await db.flush()
    await db.refresh(db_project)
    return _build_project_response(db_project, 0, None, False)


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(project_id: int, project: ProjectUpdate, db: AsyncSession = Depends(get_db)):
    """Update a project (partial update)."""
    result = await db.execute(select(Project).where(Project.id == project_id))
    db_project = result.scalar_one_or_none()
    if db_project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")

    update_data = project.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_project, field, value)

    await db.flush()
    await db.refresh(db_project)

    # Get notes count
    notes_result = await db.execute(
        select(func.count(Note.id), func.max(Note.created_at))
        .where(Note.project_id == project_id)
    )
    notes_row = notes_result.one()

    # Check selection
    today = date.today()
    sel_result = await db.execute(
        select(DailySelection).where(
            DailySelection.project_id == project_id,
            DailySelection.date == today,
        )
    )
    is_selected = sel_result.scalar_one_or_none() is not None

    return _build_project_response(db_project, notes_row[0], notes_row[1], is_selected)


@router.delete("/{project_id}")
async def delete_project(project_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a project and all its notes (cascade)."""
    result = await db.execute(
        select(Project).options(selectinload(Project.notes), selectinload(Project.daily_selections))
        .where(Project.id == project_id)
    )
    db_project = result.scalar_one_or_none()
    if db_project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")

    await db.delete(db_project)
    await db.flush()
    return {"ok": True}


@router.post("/{project_id}/select-today", response_model=ProjectResponse)
async def toggle_select_today(project_id: int, db: AsyncSession = Depends(get_db)):
    """Toggle project selection for today."""
    # Check project exists
    result = await db.execute(select(Project).where(Project.id == project_id))
    db_project = result.scalar_one_or_none()
    if db_project is None:
        raise HTTPException(status_code=404, detail="Проект не найден")

    today = date.today()

    # Check if already selected
    sel_result = await db.execute(
        select(DailySelection).where(
            DailySelection.project_id == project_id,
            DailySelection.date == today,
        )
    )
    existing = sel_result.scalar_one_or_none()

    if existing:
        await db.delete(existing)
        is_selected = False
    else:
        db.add(DailySelection(project_id=project_id, date=today))
        is_selected = True

    await db.flush()

    # Get notes count
    notes_result = await db.execute(
        select(func.count(Note.id), func.max(Note.created_at))
        .where(Note.project_id == project_id)
    )
    notes_row = notes_result.one()

    return _build_project_response(db_project, notes_row[0], notes_row[1], is_selected)
