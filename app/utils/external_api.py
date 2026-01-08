import httpx
from app.core.config import API_BASE_URL, API_KEY
from fastapi import HTTPException, status


HEADERS = {"x-cg-demo-api-key": API_KEY} if API_KEY else {}


def _raise_upstream_error(exc: httpx.HTTPStatusError) -> None:
    status = exc.response.status_code
    if status == 429:
        raise HTTPException(status_code=429, detail="Rate limit from service")
    if 400 <= status < 500:
        raise HTTPException(status_code=502, detail="Service rejected request")
    raise HTTPException(status_code=503, detail="Service error")


async def _request_json(path: str, params: dict | None = None):
    async with httpx.AsyncClient(base_url=API_BASE_URL, timeout=10) as client:
        try:
            resp = await client.get(path, headers=HEADERS, params=params)
            resp.raise_for_status()
            return resp.json()
        except httpx.ConnectError as exc:
            raise HTTPException(status_code=503, detail="No connection") from exc
        except httpx.RequestError as exc:
            raise HTTPException(status_code=503, detail="Service unavailable") from exc
        except httpx.HTTPStatusError as exc:
            _raise_upstream_error(exc)
        except ValueError as exc:
            raise HTTPException(
                status_code=502, detail="Upstream returned invalid JSON"
            ) from exc


async def fetch_currencies():
    return await _request_json("/simple/supported_vs_currencies")


async def fetch_rate(symbols: str, convert_currency: str):
    params = {
        "vs_currencies": convert_currency,
        "symbols": symbols,
        "include_24hr_change": True,
        "include_last_updated_at": True,
    }

    return await _request_json("/simple/price", params=params)
