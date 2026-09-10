"""Regression tests for the security/bug fixes."""

from fastapi import status


# ---------- 401 vs 422（缺 Authorization 头必须 401，不是 422） ----------

def test_missing_auth_header_returns_401_not_422(client):
    response = client.post("/api/v1/posts/", json={
        "title": "T", "content": "C",
    })
    assert response.status_code == 401
    assert response.headers.get("www-authenticate") == "Bearer"


def test_malformed_auth_header_returns_401(client):
    response = client.post(
        "/api/v1/posts/",
        json={"title": "T", "content": "C"},
        headers={"Authorization": "Basic abc"},
    )
    assert response.status_code == 401


# ---------- PUT /users/me（原实现必然 500） ----------

def test_update_profile_works(client, auth_headers):
    response = client.put("/api/v1/users/me", json={
        "display_name": "New Name",
        "bio": "hello",
        "avatar_url": "http://example.com/a.png",
    }, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["display_name"] == "New Name"
    assert data["bio"] == "hello"


def test_update_profile_can_clear_bio(client, auth_headers):
    client.put("/api/v1/users/me", json={"bio": "something"}, headers=auth_headers)
    response = client.put("/api/v1/users/me", json={"bio": ""}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["bio"] == ""


# ---------- 草稿保护 ----------

def _create_post(client, headers, title, st):
    return client.post("/api/v1/posts/", json={
        "title": title, "content": "content", "status": st,
    }, headers=headers).json()


def test_draft_hidden_from_anonymous(client, auth_headers):
    post = _create_post(client, auth_headers, "Draft Post", "draft")
    # 匿名列表看不到
    listing = client.get("/api/v1/posts/").json()
    assert all(p["id"] != post["id"] for p in listing["items"])
    # 匿名详情 404（不泄露存在性）
    assert client.get(f"/api/v1/posts/{post['id']}").status_code == 404
    # 作者本人可见
    resp = client.get(f"/api/v1/posts/{post['id']}", headers=auth_headers)
    assert resp.status_code == 200


def test_draft_list_only_own_drafts(client, auth_headers):
    _create_post(client, auth_headers, "My Draft", "draft")
    resp = client.get("/api/v1/posts/", params={"status": "draft"}, headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()["items"]) == 1


def test_anonymous_cannot_request_drafts(client, auth_headers):
    _create_post(client, auth_headers, "Hidden", "draft")
    resp = client.get("/api/v1/posts/", params={"status": "draft"})
    assert resp.status_code == 200
    assert resp.json()["items"] == []


# ---------- XSS 清理 ----------

def test_markdown_xss_sanitized(client, auth_headers):
    post = client.post("/api/v1/posts/", json={
        "title": "XSS Test", "content": 'hello <script>alert(1)</script> <img src=x onerror=alert(2)>',
        "status": "published",
    }, headers=auth_headers).json()
    assert "<script>" not in (post["content_html"] or "")
    assert "onerror" not in (post["content_html"] or "")


# ---------- refresh token 走 body ----------

def test_refresh_token_in_body(client, test_user):
    login = client.post("/api/v1/auth/login", json={
        "username": "testuser", "password": "testpass123",
    }).json()
    resp = client.post("/api/v1/auth/refresh", json={
        "refresh_token": login["refresh_token"],
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_refresh_token_not_in_query(client, test_user):
    login = client.post("/api/v1/auth/login", json={
        "username": "testuser", "password": "testpass123",
    }).json()
    resp = client.post(f"/api/v1/auth/refresh?refresh_token={login['refresh_token']}")
    assert resp.status_code == 422  # 必须走 body


# ---------- 权限：普通用户不能管理全站元数据 ----------

def test_category_create_requires_admin(client, auth_headers, admin_headers):
    body = {"name": "Cat", "slug": "cat"}
    assert client.post("/api/v1/categories/", json=body, headers=auth_headers).status_code == 403
    assert client.post("/api/v1/categories/", json=body, headers=admin_headers).status_code == 201


def test_tag_delete_requires_admin(client, auth_headers, admin_headers):
    tag = client.post("/api/v1/tags/", json={"name": "T", "slug": "t"}, headers=admin_headers).json()
    assert client.delete(f"/api/v1/tags/{tag['id']}", headers=auth_headers).status_code == 403
    assert client.delete(f"/api/v1/tags/{tag['id']}", headers=admin_headers).status_code == 204


def test_user_listing_requires_admin(client, auth_headers, admin_headers):
    assert client.get("/api/v1/users/", headers=auth_headers).status_code == 403
    resp = client.get("/api/v1/users/", headers=admin_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# ---------- 隐私：邮箱不泄露 ----------

def test_public_user_profile_has_no_email(client, test_user):
    resp = client.get(f"/api/v1/users/{test_user.id}")
    assert resp.status_code == 200
    assert "email" not in resp.json()


def test_post_author_has_no_email(client, auth_headers):
    post = _create_post(client, auth_headers, "Privacy", "published")
    resp = client.get(f"/api/v1/posts/{post['id']}")
    assert "email" not in resp.json()["author"]


def test_comment_output_has_no_email(client, auth_headers):
    post = _create_post(client, auth_headers, "Comment Post", "published")
    resp = client.post("/api/v1/comments/", json={
        "post_id": post["id"],
        "content": "nice",
        "author_name": "Anon",
        "author_email": "anon@example.com",
    })
    assert resp.status_code == 201
    assert "author_email" not in resp.json()


# ---------- 匿名评论 ----------

def test_anonymous_comment_with_name(client, auth_headers):
    post = _create_post(client, auth_headers, "Anon Comment", "published")
    resp = client.post("/api/v1/comments/", json={
        "post_id": post["id"], "content": "hi", "author_name": "Guest",
    })
    assert resp.status_code == 201
    assert resp.json()["author_name"] == "Guest"


def test_anonymous_comment_without_name_rejected(client, auth_headers):
    post = _create_post(client, auth_headers, "Anon Comment 2", "published")
    resp = client.post("/api/v1/comments/", json={
        "post_id": post["id"], "content": "hi",
    })
    assert resp.status_code == 401


# ---------- slug：中文标题与重复标题 ----------

def test_chinese_title_gets_slug(client, auth_headers):
    post = _create_post(client, auth_headers, "中文标题测试", "published")
    assert post["slug"]  # 非空


def test_duplicate_titles_get_unique_slugs(client, auth_headers):
    p1 = _create_post(client, auth_headers, "Same Title", "published")
    p2 = _create_post(client, auth_headers, "Same Title", "published")
    assert p1["slug"] != p2["slug"]


# ---------- comment_count（原来恒为 0） ----------

def test_comment_count_reflects_approved_comments(client, auth_headers, admin_headers):
    post = _create_post(client, auth_headers, "Counted", "published")
    c = client.post("/api/v1/comments/", json={
        "post_id": post["id"], "content": "one",
    }, headers=auth_headers).json()
    # 未批准的评论不计入
    before = client.get(f"/api/v1/posts/{post['id']}").json()["comment_count"]
    assert before == 0
    client.put(f"/api/v1/comments/{c['id']}/approve", headers=admin_headers)
    after = client.get(f"/api/v1/posts/{post['id']}").json()["comment_count"]
    assert after == 1


# ---------- 楼中楼（原自引用关系方向写反） ----------

def test_comment_replies_nest_correctly(client, auth_headers, admin_headers):
    post = _create_post(client, auth_headers, "Nested", "published")
    parent = client.post("/api/v1/comments/", json={
        "post_id": post["id"], "content": "parent",
    }, headers=auth_headers).json()
    child = client.post("/api/v1/comments/", json={
        "post_id": post["id"], "content": "child", "parent_id": parent["id"],
    }, headers=auth_headers).json()
    # 审批两条（管理员）
    client.put(f"/api/v1/comments/{parent['id']}/approve", headers=admin_headers)
    client.put(f"/api/v1/comments/{child['id']}/approve", headers=admin_headers)
    listing = client.get(f"/api/v1/comments/post/{post['id']}").json()
    parent_out = next(c for c in listing if c["id"] == parent["id"])
    assert isinstance(parent_out["replies"], list)
    assert len(parent_out["replies"]) == 1
    assert parent_out["replies"][0]["id"] == child["id"]
