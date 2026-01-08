# tests/api/test_myprofile.py
import pytest
import jwt
from types import SimpleNamespace
from datetime import datetime, timedelta, timezone

import app.core.security as security
from app.core.security import create_access_token, create_refresh_token


@pytest.mark.asyncio
async def test_myprofile_no_cookie(client):
    response = await client.get("/auth/myprofile")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_myprofile_invalid_token(client):
    client.cookies.set("access_token", "bad.token")

    response = await client.get("/auth/myprofile")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


@pytest.mark.asyncio
async def test_myprofile_expired_token(client, monkeypatch):
    monkeypatch.setattr(security, "SECRET", "test-secret")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": "1",
        "type": "access",
        "iat": now - timedelta(minutes=10),
        "exp": now - timedelta(minutes=5),
        "jti": "expired",
    }
    token = jwt.encode(payload, security.SECRET, algorithm=security.ALGORITHM)

    client.cookies.set("access_token", token)
    response = await client.get("/auth/myprofile")

    assert response.status_code == 401
    assert response.json() == {"detail": "Token expired"}


@pytest.mark.asyncio
async def test_myprofile_wrong_token_type(client, monkeypatch):
    monkeypatch.setattr(security, "SECRET", "test-secret")

    token = create_refresh_token(1)
    client.cookies.set("access_token", token)

    response = await client.get("/auth/myprofile")

    assert response.status_code == 400
    assert response.json() == {"detail": "Invalid token type"}


@pytest.mark.asyncio
async def test_myprofile_ok(client, fake_users, monkeypatch):
    monkeypatch.setattr(security, "SECRET", "test-secret")

    user = SimpleNamespace(
        id=fake_users[0]["id"],
        login=fake_users[0]["username"],
        email=fake_users[0]["email"],
    )

    async def fake_get_user_by_id(user_id: int):
        return user

    monkeypatch.setattr(security, "get_user_by_id", fake_get_user_by_id)

    token = create_access_token(user.id)
    client.cookies.set("access_token", token)

    response = await client.get("/auth/myprofile")

    assert response.status_code == 200
    assert response.json() == {
        "id": user.id,
        "login": user.login,
        "email": user.email,
    }
