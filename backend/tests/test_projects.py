import pytest


@pytest.mark.asyncio
async def test_create_project(async_client):
    """POST /api/projects/ creates a project and returns 201."""
    response = await async_client.post("/api/projects/", json={"name": "Test Project"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Project"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_project_validation(async_client):
    """POST /api/projects/ without name returns 422."""
    response = await async_client.post("/api/projects/", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_list_projects(async_client):
    """GET /api/projects/ returns list of projects."""
    await async_client.post("/api/projects/", json={"name": "Project A"})
    await async_client.post("/api/projects/", json={"name": "Project B"})
    response = await async_client.get("/api/projects/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_update_project(async_client):
    """PUT /api/projects/{id} updates project fields."""
    create_resp = await async_client.post("/api/projects/", json={"name": "Original"})
    project_id = create_resp.json()["id"]

    update_resp = await async_client.put(f"/api/projects/{project_id}", json={"name": "Updated"})
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Updated"


@pytest.mark.asyncio
async def test_delete_project(async_client):
    """DELETE /api/projects/{id} removes the project."""
    create_resp = await async_client.post("/api/projects/", json={"name": "ToDelete"})
    project_id = create_resp.json()["id"]

    del_resp = await async_client.delete(f"/api/projects/{project_id}")
    assert del_resp.status_code == 200

    # Verify it's gone - list should be empty
    list_resp = await async_client.get("/api/projects/")
    projects = list_resp.json()
    assert all(p["id"] != project_id for p in projects)


@pytest.mark.asyncio
async def test_select_today(async_client):
    """POST /api/projects/{id}/select-today selects project for today."""
    create_resp = await async_client.post("/api/projects/", json={"name": "Select Me"})
    project_id = create_resp.json()["id"]

    select_resp = await async_client.post(f"/api/projects/{project_id}/select-today")
    assert select_resp.status_code == 200
    assert select_resp.json()["is_selected_today"] is True


@pytest.mark.asyncio
async def test_deselect_today(async_client):
    """Toggle select-today twice deselects the project."""
    create_resp = await async_client.post("/api/projects/", json={"name": "Toggle Me"})
    project_id = create_resp.json()["id"]

    # Select
    await async_client.post(f"/api/projects/{project_id}/select-today")
    # Deselect
    deselect_resp = await async_client.post(f"/api/projects/{project_id}/select-today")
    assert deselect_resp.json()["is_selected_today"] is False
