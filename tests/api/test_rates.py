# tests/api/test_rates.py
import pytest
from fastapi import HTTPException

from main import app
from app.core.config import BASE_CURRENCY_TO_CONVERT
import app.api.endpoints.currency as currency_endpoints


@pytest.mark.asyncio
async def test_rates_unauthorized(client):
    response = await client.get("/money/rates?symbols=btc")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_rates_ok(client, override_current_user, monkeypatch):
    captured = {}

    async def fake_fetch_rate(symbols, convert_currency):
        captured["symbols"] = symbols
        captured["convert_currency"] = convert_currency
        return {"btc": {"usd": 123}}

    monkeypatch.setattr(currency_endpoints, "fetch_rate", fake_fetch_rate)

    response = await client.get("/money/rates?symbols=btc,eth&convert_currency=eur")

    assert response.status_code == 200
    assert response.json() == {"btc": {"usd": 123}}
    assert captured["symbols"] == "btc,eth"
    assert captured["convert_currency"] == "eur"


@pytest.mark.asyncio
async def test_rates_default_convert_currency(
    client, override_current_user, monkeypatch
):
    captured = {}

    async def fake_fetch_rate(symbols, convert_currency):
        captured["symbols"] = symbols
        captured["convert_currency"] = convert_currency
        return {"btc": {"usd": 123}}

    monkeypatch.setattr(currency_endpoints, "fetch_rate", fake_fetch_rate)

    response = await client.get("/money/rates?symbols=btc")

    assert response.status_code == 200
    assert captured["convert_currency"] == BASE_CURRENCY_TO_CONVERT


@pytest.mark.asyncio
async def test_rates_symbols_empty(client, override_current_user):
    response = await client.get("/money/rates?symbols=,,")

    assert response.status_code == 400
    assert response.json() == {"detail": "Symbols required"}


@pytest.mark.asyncio
async def test_rates_symbol_too_short(client, override_current_user):
    response = await client.get("/money/rates?symbols=ab")

    assert response.status_code == 400
    assert response.json() == {"detail": "Each symbol must be >= 3 chars"}


@pytest.mark.asyncio
async def test_rates_missing_symbols(client, override_current_user):
    response = await client.get("/money/rates")

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_rates_upstream_error(client, override_current_user, monkeypatch):
    async def fake_fetch_rate(symbols, convert_currency):
        raise HTTPException(status_code=503, detail="No connection")

    monkeypatch.setattr(currency_endpoints, "fetch_rate", fake_fetch_rate)

    response = await client.get("/money/rates?symbols=btc")

    assert response.status_code == 503
    assert response.json() == {"detail": "No connection"}
