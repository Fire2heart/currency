from fastapi import APIRouter, Depends, Query, HTTPException
from pydantic import BaseModel

from app.core.security import get_current_user
from app.utils.external_api import fetch_currencies, fetch_rate
from app.core.config import BASE_CURRENCY_TO_CONVERT

router = APIRouter(prefix="/money", tags=["money"])


@router.get("/currencies")
async def get_possible_currencies(current_user=Depends(get_current_user)):
    return await fetch_currencies()


def parse_symbols(
    symbols: str = Query(..., description="Comma-separated symbols, e.g. btc,eth,sol")
) -> list[str]:
    parts = [s.strip() for s in symbols.split(",") if s.strip()]
    if not parts:
        raise HTTPException(status_code=400, detail="Symbols required")
    for s in parts:
        if len(s) < 3:
            raise HTTPException(
                status_code=400, detail="Each symbol must be >= 3 chars"
            )
    return parts


@router.get("/rates")
async def get_rates(
    symbols: list[str] = Depends(parse_symbols),
    convert_currency: str | None = BASE_CURRENCY_TO_CONVERT,
    current_user=Depends(get_current_user),
):
    symbols_str = ",".join(symbols)

    return await fetch_rate(symbols_str, convert_currency)
