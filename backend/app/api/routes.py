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
from binance.exceptions import BinanceAPIException

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health")
def health():
    """Check connectivity to Binance Futures Testnet."""
    return binance_client.health_check()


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
        logger.warning("Validation error: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))

    except BinanceAPIException as exc:
        logger.error("Binance API error: %s", exc.message)
        raise HTTPException(status_code=400, detail=f"Binance API Error: {exc.message}")

    except Exception as exc:
        logger.exception("Unexpected error while placing order")
        raise HTTPException(status_code=500, detail="An unexpected error occurred. Please try again.")
