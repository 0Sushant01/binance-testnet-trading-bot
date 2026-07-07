"""
Order service — the central business logic layer.

This module is used by BOTH the CLI and the FastAPI route.
It performs pure-Python validation (no dependency on FastAPI or Pydantic),
logs structured request/response blocks, executes the trade via
binance_client, and returns a clean result dict.
"""

import logging
from app.services import binance_client

logger = logging.getLogger(__name__)

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT")
SEPARATOR = "=" * 48


def validate(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
) -> None:
    """
    Validate order parameters.

    Raises:
        ValueError: If any parameter is invalid.
    """
    errors: list[str] = []

    # Symbol
    if not symbol or not symbol.strip():
        errors.append("Symbol is required.")

    # Side
    if side not in VALID_SIDES:
        errors.append(f"Side must be one of {VALID_SIDES}. Got: '{side}'.")

    # Order type
    if order_type not in VALID_ORDER_TYPES:
        errors.append(f"Order type must be one of {VALID_ORDER_TYPES}. Got: '{order_type}'.")

    # Quantity
    if quantity is None or quantity <= 0:
        errors.append(f"Quantity must be greater than 0. Got: {quantity}.")

    # Price (required for LIMIT)
    if order_type == "LIMIT":
        if price is None or price <= 0:
            errors.append(f"Price is required and must be > 0 for LIMIT orders. Got: {price}.")

    if errors:
        raise ValueError(" | ".join(errors))


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None = None,
) -> dict:
    """
    Validate, execute, and return the result of a futures order.

    Args:
        symbol: Trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        order_type: MARKET or LIMIT.
        quantity: Order size.
        price: Limit price (required for LIMIT).

    Returns:
        dict with success flag and order details.

    Raises:
        ValueError: On validation failure.
        Exception: On Binance API / network errors.
    """
    # Normalize inputs
    symbol = symbol.strip().upper()
    side = side.strip().upper()
    order_type = order_type.strip().upper()

    # Validate
    validate(symbol, side, order_type, quantity, price)

    # Log request
    _log_request(symbol, side, order_type, quantity, price)

    # Execute on Binance
    raw_response = binance_client.execute_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )

    order_id = raw_response.get("orderId")

    # Fetch full order details for richer response
    try:
        details = binance_client.fetch_order(symbol=symbol, order_id=order_id)
    except Exception:
        details = raw_response

    result = {
        "success": True,
        "orderId": details.get("orderId"),
        "symbol": details.get("symbol"),
        "side": details.get("side"),
        "type": details.get("type"),
        "status": details.get("status"),
        "executedQty": details.get("executedQty", "0"),
        "avgPrice": details.get("avgPrice", "0"),
        "origQty": details.get("origQty", str(quantity)),
        "time": details.get("time"),
    }

    # Log response
    _log_response(result)

    return result


def _log_request(
    symbol: str, side: str, order_type: str, quantity: float, price: float | None
) -> None:
    """Log a structured order request block."""
    price_display = str(price) if price is not None else "-"
    logger.info(
        "\n%s\n  ORDER REQUEST\n%s\n"
        "  Symbol   : %s\n"
        "  Side     : %s\n"
        "  Type     : %s\n"
        "  Quantity : %s\n"
        "  Price    : %s\n"
        "%s",
        SEPARATOR, SEPARATOR,
        symbol, side, order_type, quantity, price_display,
        SEPARATOR,
    )


def _log_response(result: dict) -> None:
    """Log a structured order response block."""
    logger.info(
        "\n%s\n  ORDER RESPONSE\n%s\n"
        "  Order ID      : %s\n"
        "  Status        : %s\n"
        "  Executed Qty  : %s\n"
        "  Average Price : %s\n"
        "%s",
        SEPARATOR, SEPARATOR,
        result.get("orderId"),
        result.get("status"),
        result.get("executedQty"),
        result.get("avgPrice"),
        SEPARATOR,
    )
