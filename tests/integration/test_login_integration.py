import pytest
from types import SimpleNamespace


@pytest.mark.asyncio
async def test_login_ok_sets_cookies(client, valid_password, fake_users):
    user_obj = SimpleNamespace(**fake_users[5])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": user_obj.email,
    }

    response_register = await client.post("/auth/register", json=payload)
    assert response_register.status_code == 200

    response = await client.get(
        "/auth/login", auth=(payload["login"], payload["password"])
    )
    assert response.status_code == 200
    assert response.json() == {"message": f"Welcome back {payload['login']}!"}

    assert response.cookies.get("access_token")
    assert response.cookies.get("refresh_token")


# @pytest.mark.asyncio
# async def test_login_user_not_found(client):
#     response = await client.get("/auth/login", auth=("no_such_user", "Qwerty!234"))
#     assert response.status_code == 404
#     assert response.json() == {"detail": "No such user"}


@pytest.mark.asyncio
async def test_login_wrong_password(client, valid_password, fake_users):
    user_obj = SimpleNamespace(**fake_users[6])

    payload = {
        "login": user_obj.username,
        "password": valid_password,
        "email": user_obj.email,
    }

    response_register = await client.post("/auth/register", json=payload)
    assert response_register.status_code == 200

    response = await client.get("/auth/login", auth=(payload["login"], "Wrong!234"))
    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong password"}
    assert response.headers.get("www-authenticate") == "Basic"


@pytest.mark.asyncio
async def test_login_no_auth(client):
    response = await client.get("/auth/login")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"
