"""Quick test script to verify the blog system works."""

import httpx
import sys
import time

BASE = "http://127.0.0.1:8000"
client = httpx.Client(verify=False)
client.proxies = {}

def test():
    # 1. Health check
    r = client.get(f"{BASE}/health")
    print(f"Health: {r.status_code} {r.json()}")

    # 2. Register (use unique name)
    ts = int(time.time())
    username = f"user{ts}"
    r = client.post(f"{BASE}/api/v1/auth/register", json={
        "username": username,
        "email": f"{username}@example.com",
        "password": "test123",
        "display_name": "Test User",
    })
    print(f"Register: {r.status_code}", end="")
    if r.status_code == 201:
        print(f" ✅ username={r.json()['username']}")
    else:
        print(f" ❌ {r.text}")
        sys.exit(1)

    # 3. Login
    r = client.post(f"{BASE}/api/v1/auth/login", json={
        "username": username,
        "password": "test123",
    })
    print(f"Login: {r.status_code}", end="")
    if r.status_code == 200:
        token = r.json()["access_token"]
        print(f" ✅ token OK")
    else:
        print(f" ❌ {r.text}")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {token}"}

    # 4. Create post
    r = client.post(f"{BASE}/api/v1/posts/", json={
        "title": f"Hello World {ts}",
        "content": "**Bold** and *italic* content",
        "status": "published",
    }, headers=headers)
    print(f"Create Post: {r.status_code}", end="")
    if r.status_code == 201:
        print(f" ✅ slug={r.json()['slug']}")
    else:
        print(f" ❌ {r.text}")
        sys.exit(1)

    # 5. List posts
    r = client.get(f"{BASE}/api/v1/posts/")
    print(f"List Posts: {r.status_code}", end="")
    if r.status_code == 200:
        print(f" ✅ total={r.json()['total']}")

    # 6. Create category
    r = client.post(f"{BASE}/api/v1/categories/", json={
        "name": f"Tech{ts}", "slug": f"tech{ts}",
    }, headers=headers)
    print(f"Create Category: {r.status_code}", end="")
    if r.status_code == 201:
        print(f" ✅ name={r.json()['name']}")
    else:
        print(f" ❌ {r.text}")
        sys.exit(1)

    # 7. Create tag
    r = client.post(f"{BASE}/api/v1/tags/", json={
        "name": f"python{ts}", "slug": f"python{ts}",
    }, headers=headers)
    print(f"Create Tag: {r.status_code}", end="")
    if r.status_code == 201:
        print(f" ✅ name={r.json()['name']}")
    else:
        print(f" ❌ {r.text}")
        sys.exit(1)

    print("\n✅ All API tests passed!")

test()