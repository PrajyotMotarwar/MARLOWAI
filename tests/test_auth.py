"""Tests for user authentication, account creation, and GitHub link connection."""

import uuid
import pytest
from fastapi.testclient import TestClient

from marlow.server import auth as auth_module
from marlow.server.app import app


@pytest.fixture
def client(monkeypatch):
    async def mock_fetch_github(username: str):
        return {
            "avatar_url": f"https://github.com/{username}.png",
            "bio": "Mocked GitHub Bio",
            "public_repos": 12,
            "profile_url": f"https://github.com/{username}",
            "api_verified": True,
        }

    monkeypatch.setattr(auth_module, "fetch_github_metadata", mock_fetch_github)
    return TestClient(app)


def test_parse_github_link_variants():
    # Profile URL
    res1 = auth_module.parse_github_link("https://github.com/octocat")
    assert res1["username"] == "octocat"
    assert res1["profile_url"] == "https://github.com/octocat"
    assert res1["repo_url"] is None

    # Repo URL with trailing .git
    res2 = auth_module.parse_github_link("https://github.com/marlow-ai/hq-voxel.git")
    assert res2["username"] == "marlow-ai"
    assert res2["profile_url"] == "https://github.com/marlow-ai"
    assert res2["repo_url"] == "https://github.com/marlow-ai/hq-voxel"

    # Handle with @
    res3 = auth_module.parse_github_link("@dev_user-1".replace("_", "-"))
    assert res3["username"] == "dev-user-1"
    assert res3["profile_url"] == "https://github.com/dev-user-1"

    # Non-GitHub domain rejected
    with pytest.raises(auth_module.AuthError):
        auth_module.parse_github_link("https://gitlab.com/someone/repo")


def test_register_login_and_github_link_flow(client):
    suffix = uuid.uuid4().hex[:6]
    username = f"arch_{suffix}"
    email = f"{username}@example.com"
    password = "StrongPassword123!"

    # 1. Create account with GitHub repository link
    reg_res = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "full_name": "Alex Mercer",
            "github_link": "https://github.com/octocat/Hello-World",
        },
    )
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert reg_data["status"] == "created"
    token = reg_data["token"]
    assert reg_data["user"]["username"] == username
    assert reg_data["user"]["github_connected"] is True
    assert reg_data["user"]["github_username"] == "octocat"
    assert reg_data["user"]["github_repo_url"] == "https://github.com/octocat/Hello-World"

    # 2. Duplicate registration blocked
    dup_res = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "email": email,
            "password": password,
            "full_name": "Alex Mercer",
            "github_link": "https://github.com/octocat",
        },
    )
    assert dup_res.status_code == 409

    # 3. Sign in by email
    login_res = client.post(
        "/api/auth/login",
        json={"identifier": email, "password": password},
    )
    assert login_res.status_code == 200
    login_token = login_res.json()["token"]
    assert login_token

    # 4. Wrong password rejected
    bad_login = client.post(
        "/api/auth/login",
        json={"identifier": username, "password": "wrong_password"},
    )
    assert bad_login.status_code == 401

    # 5. Fetch current user profile (/api/auth/me)
    me_res = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["user"]["email"] == email

    # 6. Update / re-link GitHub account
    link_res = client.post(
        "/api/auth/github/link",
        headers={"Authorization": f"Bearer {token}"},
        json={"github_link": "https://github.com/torvalds/linux"},
    )
    assert link_res.status_code == 200
    linked_user = link_res.json()["user"]
    assert linked_user["github_username"] == "torvalds"
    assert linked_user["github_repo_url"] == "https://github.com/torvalds/linux"
    assert linked_user["github_connected"] is True

    # 7. Reject invalid link
    bad_link = client.post(
        "/api/auth/github/link",
        headers={"Authorization": f"Bearer {token}"},
        json={"github_link": "https://notgithub.com/evil"},
    )
    assert bad_link.status_code == 400

    # 8. Unlink GitHub
    unlink_res = client.post(
        "/api/auth/github/unlink",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert unlink_res.status_code == 200
    unlinked_user = unlink_res.json()["user"]
    assert unlinked_user["github_connected"] is False
    assert unlinked_user["github_username"] is None


def test_register_requires_github_compulsory(tmp_path: Path):
    client = TestClient(app)
    res = client.post(
        "/api/auth/register",
        json={
            "username": f"nogh_{tmp_path.name}",
            "email": f"nogh_{tmp_path.name}@example.com",
            "password": "StrongPassword123!",
            "full_name": "No GitHub",
        },
    )
    assert res.status_code == 400
    assert "compulsory" in res.json()["detail"].lower()

    # 9. OAuth status endpoint
    oauth_res = client.get("/api/auth/github/status")
    assert oauth_res.status_code == 200
    assert "oauth_configured" in oauth_res.json()
