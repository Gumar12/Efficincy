import pytest


@pytest.fixture
async def project_id(async_client):
    """Create a project and return its ID for note tests."""
    resp = await async_client.post("/api/projects/", json={"name": "Notes Project"})
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_create_note(async_client, project_id):
    """POST /api/notes/ creates a note linked to project and session."""
    response = await async_client.post("/api/notes/", json={
        "content": "Test note content",
        "project_id": project_id,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["content"] == "Test note content"
    assert data["project_id"] == project_id
    assert data["session_id"] is not None
    assert "id" in data


@pytest.mark.asyncio
async def test_note_with_project(async_client, project_id):
    """Note response includes project_name."""
    await async_client.post("/api/notes/", json={
        "content": "Note with project",
        "project_id": project_id,
    })
    response = await async_client.get("/api/notes/")
    data = response.json()
    assert len(data) > 0
    assert data[0]["project_name"] == "Notes Project"


@pytest.mark.asyncio
async def test_list_notes_by_project(async_client):
    """GET /api/notes/?project_id=X filters by project."""
    # Create two projects
    p1 = (await async_client.post("/api/projects/", json={"name": "Project 1"})).json()["id"]
    p2 = (await async_client.post("/api/projects/", json={"name": "Project 2"})).json()["id"]

    # Create notes for each
    await async_client.post("/api/notes/", json={"content": "Note for P1", "project_id": p1})
    await async_client.post("/api/notes/", json={"content": "Note for P2", "project_id": p2})

    # Filter by project 1
    response = await async_client.get(f"/api/notes/?project_id={p1}")
    data = response.json()
    assert len(data) == 1
    assert data[0]["project_id"] == p1


@pytest.mark.asyncio
async def test_update_note(async_client, project_id):
    """PUT /api/notes/{id} updates content."""
    create_resp = await async_client.post("/api/notes/", json={
        "content": "Original content",
        "project_id": project_id,
    })
    note_id = create_resp.json()["id"]

    update_resp = await async_client.put(f"/api/notes/{note_id}", json={"content": "Updated content"})
    assert update_resp.status_code == 200
    assert update_resp.json()["content"] == "Updated content"


@pytest.mark.asyncio
async def test_delete_note(async_client, project_id):
    """DELETE /api/notes/{id} removes the note."""
    create_resp = await async_client.post("/api/notes/", json={
        "content": "To be deleted",
        "project_id": project_id,
    })
    note_id = create_resp.json()["id"]

    del_resp = await async_client.delete(f"/api/notes/{note_id}")
    assert del_resp.status_code == 200

    # Verify it's gone
    list_resp = await async_client.get(f"/api/notes/?project_id={project_id}")
    notes = list_resp.json()
    assert all(n["id"] != note_id for n in notes)
