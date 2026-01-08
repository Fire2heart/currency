import pytest
from types import SimpleNamespace


@pytest.mark.asyncio
async def test_register_good(fake_users, valid_password, client, override_get_db):
    user_obj = SimpleNamespace(**fake_users[0])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 200
    assert response.json() == {"message": f"User {payload['login']} registered!"}


@pytest.mark.asyncio
async def test_register_already_exist(
    fake_users, valid_password, client, override_get_db
):
    user_obj = SimpleNamespace(**fake_users[1])
    override_get_db(user_obj)

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 409
    assert response.json() == {"detail": "Such user already exist"}


@pytest.mark.asyncio
async def test_register_invalid_email(
    fake_users, valid_password, client, override_get_db
):
    user_obj = SimpleNamespace(**fake_users[2])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": "not-an-email",
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 422
    body = response.json()

    assert "detail" in body
    assert any("email" in err.get("loc", []) for err in body["detail"])


@pytest.mark.asyncio
async def test_register_password_too_short(fake_users, client, override_get_db):
    user_obj = SimpleNamespace(**fake_users[3])

    payload = {
        "login": user_obj.username,
        "password": "Q!1",
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 422
    body = response.json()

    assert "detail" in body
    assert any("password" in err.get("loc", []) for err in body["detail"])


@pytest.mark.asyncio
async def test_register_missing_login(
    fake_users, valid_password, client, override_get_db
):
    user_obj = SimpleNamespace(**fake_users[4])

    payload = {
        "password": valid_password,
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 422
    body = response.json()

    assert "detail" in body
    assert any("login" in err.get("loc", []) for err in body["detail"])
