"""
FastAPI API routes.

Provides REST endpoints for querying account status, active positions,
open orders, trade history, order history, and executing orders/closures.
"""

import logging
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.models.order import OrderRequest
from app.services import order_service, binance_client

logger = logging.getLogger(__name__)
router = APIRouter()


class ClosePositionRequest(BaseModel):
    """Payload to close an active position."""
    symbol: str = Field(..., description="Symbol of position to close, e.g. BTCUSDT")


@router.get("/health")
def health():
    """
    Check connectivity, server time, and authorization status
    against the Binance Futures Testnet API.
    """
    res = binance_client.health_check()
    if res.get("status") != "ok":
        raise HTTPException(
            status_code=503,
            detail=f"Binance service unhealthy: {res.get('detail')}"
        )
    return {
        "status": res["status"],
        "exchange": res["exchange"],
        "serverTime": res["serverTime"],
        "connectivity": res["connectivity"],
        "apiAuthentication": res["apiAuthentication"]
    }


@router.get("/api/account")
def get_account():
    """Fetch wallet, margin, and unrealized profit details."""
    try:
        return order_service.account()
    except Exception as exc:
        logger.error("API error on GET /api/account: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/api/positions")
def get_positions():
    """Fetch active risk positions (where positionAmt != 0)."""
    try:
        return order_service.positions()
    except Exception as exc:
        logger.error("API error on GET /api/positions: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/api/open-orders")
def get_open_orders():
    """Fetch current active open orders."""
    try:
        return order_service.open_orders()
    except Exception as exc:
        logger.error("API error on GET /api/open-orders: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/api/orders/{symbol}")
def get_order_history(symbol: str):
    """Fetch historical orders list for a symbol."""
    try:
        return order_service.order_history(symbol)
    except Exception as exc:
        logger.error("API error on GET /api/orders/%s: %s", symbol, exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/api/trades/{symbol}")
def get_trade_history(symbol: str):
    """Fetch historical executed trades list for a symbol."""
    try:
        return order_service.trade_history(symbol)
    except Exception as exc:
        logger.error("API error on GET /api/trades/%s: %s", symbol, exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/api/orders")
def place_order(payload: OrderRequest):
    """Place a new market or limit order."""
    try:
        result = order_service.place_order(
            symbol=payload.symbol,
            side=payload.side,
            order_type=payload.orderType,
            quantity=payload.quantity,
            price=payload.price,
        )
        return result
    except ValueError as exc:
        logger.warning("Validation error on API order placement: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error("Execution error on API order placement: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/api/positions/close")
def close_position(payload: ClosePositionRequest):
    """Automatically close position for the symbol."""
    try:
        result = order_service.close_position(payload.symbol)
        if isinstance(result, str):
            return {"success": False, "message": result}
        return {"success": True, "data": result}
    except Exception as exc:
        logger.error("Error on API position close for %s: %s", payload.symbol, exc)
        raise HTTPException(status_code=400, detail=str(exc))
