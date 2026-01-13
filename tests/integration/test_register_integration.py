import pytest
from types import SimpleNamespace


@pytest.mark.asyncio
async def test_register_ok(client, valid_password, fake_users):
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
async def test_register_duplicate_login(client, valid_password, fake_users):
    user_obj_1 = SimpleNamespace(**fake_users[1])
    user_obj_2 = SimpleNamespace(**fake_users[2])

    payload_1 = {
        "login": user_obj_1.username,
        "password": valid_password,
        "email": user_obj_1.email,
    }

    payload_2 = {
        "login": user_obj_1.username,
        "password": valid_password,
        "email": user_obj_2.email,
    }

    response_1 = await client.post("/auth/register", json=payload_1)
    response_2 = await client.post("/auth/register", json=payload_2)

    assert response_1.status_code == 200
    assert response_2.status_code == 409
    assert response_2.json() == {"detail": "Such user already exist"}


@pytest.mark.asyncio
async def test_register_duplicate_email(client, valid_password, fake_users):
    user_obj_1 = SimpleNamespace(**fake_users[3])
    user_obj_2 = SimpleNamespace(**fake_users[4])

    payload_1 = {
        "login": user_obj_1.username,
        "password": valid_password,
        "email": user_obj_1.email,
    }

    payload_2 = {
        "login": user_obj_2.username,
        "password": valid_password,
        "email": user_obj_1.email,
    }

    response_1 = await client.post("/auth/register", json=payload_1)
    response_2 = await client.post("/auth/register", json=payload_2)

    assert response_1.status_code == 200
    assert response_2.status_code == 409
    assert response_2.json() == {"detail": "Such user already exist"}


@pytest.mark.asyncio
async def test_register_invalid_email(client, valid_password, fake_users):
    user_obj = SimpleNamespace(**fake_users[5])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": "bademail",
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "email"


@pytest.mark.asyncio
async def test_register_password_too_short(client, fake_users):
    user_obj = SimpleNamespace(**fake_users[6])

    payload = {
        "login": user_obj.username,
        "password": "Q!12",
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 400
    assert response.json() == {"detail": "password must be at least 5 chars"}


@pytest.mark.asyncio
async def test_register_password_no_upper(client, fake_users):
    user_obj = SimpleNamespace(**fake_users[7])

    payload = {
        "login": user_obj.username,
        "password": "qw!12",
        "email": user_obj.email,
    }

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 400
    assert response.json() == {"detail": "password must have at least 1 UPPER char"}


@pytest.mark.asyncio
async def test_register_password_no_special(client, fake_users):
    user_obj = SimpleNamespace(**fake_users[8])

    payload = {
        "login": user_obj.username,
        "password": "Qwe12",
        "email": user_obj.email,
    }
    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 400
    assert response.json() == {"detail": "password must have at least 1 special char"}


@pytest.mark.asyncio
@pytest.mark.parametrize("missing_field", ["login", "password", "email"])
async def test_register_missing_field(
    client, valid_password, fake_users, missing_field
):
    user_obj = SimpleNamespace(**fake_users[9])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": user_obj.email,
    }

    payload.pop(missing_field)

    response = await client.post("/auth/register", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == missing_field
