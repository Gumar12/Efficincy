import asyncio
import os
import tempfile

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from httpx import AsyncClient, ASGITransport

from app.database import Base, get_db
from app.main import app
from app import models  # noqa: F401


@pytest.mark.asyncio
async def test_persistence():
    """Data persists across client sessions when using file-based SQLite."""
    # Use a temp file for persistence test
    tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    tmp.close()
    db_url = f"sqlite+aiosqlite:///{tmp.name}"

    try:
        # Session 1: create project
        engine1 = create_async_engine(db_url, echo=False)
        async with engine1.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        session_factory1 = async_sessionmaker(engine1, class_=AsyncSession, expire_on_commit=False)

        async def override_db1():
            async with session_factory1() as session:
                try:
                    yield session
                    await session.commit()
                except Exception:
                    await session.rollback()
                    raise

        app.dependency_overrides[get_db] = override_db1

        transport1 = ASGITransport(app=app)
        async with AsyncClient(transport=transport1, base_url="http://test") as client1:
            create_resp = await client1.post("/api/projects/", json={"name": "Persistent Project"})
            assert create_resp.status_code == 201
            project_id = create_resp.json()["id"]

        await engine1.dispose()

        # Session 2: new engine, verify data persists
        engine2 = create_async_engine(db_url, echo=False)
        session_factory2 = async_sessionmaker(engine2, class_=AsyncSession, expire_on_commit=False)

        async def override_db2():
            async with session_factory2() as session:
                try:
                    yield session
                    await session.commit()
                except Exception:
                    await session.rollback()
                    raise

        app.dependency_overrides[get_db] = override_db2

        transport2 = ASGITransport(app=app)
        async with AsyncClient(transport=transport2, base_url="http://test") as client2:
            list_resp = await client2.get("/api/projects/")
            assert list_resp.status_code == 200
            projects = list_resp.json()
            assert any(p["id"] == project_id and p["name"] == "Persistent Project" for p in projects)

        await engine2.dispose()
    finally:
        app.dependency_overrides.clear()
        # Cleanup temp file
        try:
            os.unlink(tmp.name)
        except OSError:
            pass
