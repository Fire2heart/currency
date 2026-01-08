# tests/api/test_refresh.py
import pytest
import jwt
from datetime import datetime, timedelta, timezone

import app.core.security as security
from app.core.security import create_refresh_token, create_access_token


@pytest.mark.asyncio
async def test_refresh_no_cookie(client):
    response = await client.post("/auth/refresh")

    assert response.status_code == 401
    assert response.json() == {"detail": "No refresh token"}


@pytest.mark.asyncio
async def test_refresh_invalid_token(client):

    client.cookies.set("refresh_token", "bad_token")
    response = await client.post("/auth/refresh")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid token"}


@pytest.mark.asyncio
async def test_refresh_expired_token(client, monkeypatch):
    # фиксируем SECRET, чтобы можно было подписать токен
    monkeypatch.setattr(security, "SECRET", "test-secret")

    now = datetime.now(timezone.utc)
    payload = {
        "sub": "1",
        "type": "refresh",
        "iat": now - timedelta(minutes=10),
        "exp": now - timedelta(minutes=5),
        "jti": "expired",
    }
    token = jwt.encode(payload, security.SECRET, algorithm=security.ALGORITHM)
    client.cookies.set("refresh_token", token)

    response = await client.post("/auth/refresh")

    assert response.status_code == 401
    assert response.json() == {"detail": "Refresh token expired"}


@pytest.mark.asyncio
async def test_refresh_ok_sets_access_cookie(client, monkeypatch):
    monkeypatch.setattr(security, "SECRET", "test-secret")

    token = create_refresh_token(1)
    client.cookies.set("refresh_token", token)

    response = await client.post("/auth/refresh")

    assert response.status_code == 200
    assert response.json() == {"message": "refreshed"}
    assert response.cookies.get("access_token")


@pytest.mark.asyncio
async def test_refresh_wrong_token_type(client, monkeypatch):
    monkeypatch.setattr(security, "SECRET", "test-secret")

    access_token = create_access_token(1)
    client.cookies.set("refresh_token", access_token)

    response = await client.post("/auth/refresh")

    assert response.status_code == 400
    assert response.json() == {"detail": "Wrong token type"}
