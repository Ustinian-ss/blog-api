"""Tests for post endpoints."""


def test_create_post(client, auth_headers):
    """Test creating a post."""
    response = client.post("/api/v1/posts/", json={
        "title": "Test Post",
        "content": "This is a test post content.",
        "status": "published",
    }, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Post"
    assert "slug" in data
    assert data["slug"] == "test-post"
    assert data["status"] == "published"


def test_create_post_unauthorized(client):
    """Test creating a post without auth."""
    response = client.post("/api/v1/posts/", json={
        "title": "Test Post",
        "content": "Content here",
    })
    assert response.status_code == 401


def test_list_posts(client, auth_headers):
    """Test listing posts."""
    # Create a post first
    client.post("/api/v1/posts/", json={
        "title": "Post 1",
        "content": "Content 1",
        "status": "published",
    }, headers=auth_headers)

    response = client.get("/api/v1/posts/")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1


def test_get_post(client, auth_headers):
    """Test getting a post by ID."""
    # Create a post
    create_resp = client.post("/api/v1/posts/", json={
        "title": "Test Post",
        "content": "Test content",
        "status": "published",
    }, headers=auth_headers)
    post_id = create_resp.json()["id"]

    response = client.get(f"/api/v1/posts/{post_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Post"


def test_update_post(client, auth_headers):
    """Test updating a post."""
    create_resp = client.post("/api/v1/posts/", json={
        "title": "Original",
        "content": "Original content",
        "status": "draft",
    }, headers=auth_headers)
    post_id = create_resp.json()["id"]

    response = client.put(f"/api/v1/posts/{post_id}", json={
        "title": "Updated Title",
        "content": "Updated content",
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Updated Title"


def test_delete_post(client, auth_headers):
    """Test deleting a post."""
    create_resp = client.post("/api/v1/posts/", json={
        "title": "To Delete",
        "content": "Content",
    }, headers=auth_headers)
    post_id = create_resp.json()["id"]

    response = client.delete(f"/api/v1/posts/{post_id}", headers=auth_headers)
    assert response.status_code == 204