"""
FastAPI API routes.

Provides:
  GET  /health      — Binance connection health check.
  POST /api/orders  — Place a futures order.
"""

import logging
from fastapi import APIRouter, HTTPException
from app.models.order import OrderRequest
from app.services import order_service, binance_client

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
def health():
    """Check connectivity to Binance Futures Testnet."""
    res = binance_client.health_check()
    if res.get("status") != "ok":
        raise HTTPException(
            status_code=503,
            detail=f"Binance service unhealthy: {res.get('detail')}"
        )
    return {
        "status": res["status"],
        "exchange": res["exchange"]
    }


@router.post("/api/orders")
def place_order(payload: OrderRequest):
    """
    Place a Market or Limit futures order.

    Accepts an OrderRequest JSON body, delegates to order_service,
    and returns a clean JSON response.
    """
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
        logger.error("Error on API order placement: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))
