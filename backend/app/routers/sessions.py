from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Session
from app.schemas import SessionResponse

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


async def get_or_create_session(db: AsyncSession, target_date: date | None = None) -> Session:
    """Get existing session for the date or create a new one."""
    if target_date is None:
        target_date = date.today()

    result = await db.execute(
        select(Session).where(Session.date == target_date)
    )
    session = result.scalar_one_or_none()

    if session is None:
        session = Session(date=target_date)
        db.add(session)
        await db.flush()

    return session


@router.get("/current", response_model=SessionResponse)
async def get_current_session(db: AsyncSession = Depends(get_db)):
    """Get or create session for today."""
    session = await get_or_create_session(db)
    return session
