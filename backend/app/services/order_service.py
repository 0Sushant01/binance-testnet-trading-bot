"""
Order service — the central business logic layer.

This module is used by BOTH the CLI and the FastAPI route.
It performs pure-Python validation (no dependency on FastAPI or Pydantic),
logs structured request/response/error blocks, executes the trade via
binance_client, and returns a clean result dict.
"""

import logging
from app.services import binance_client

logger = logging.getLogger(__name__)

VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT")
SEPARATOR = "=" * 50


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
        dict: Order details matching the required REST API response.

    Raises:
        ValueError: On validation failure.
        RuntimeError: On Binance API / network errors.
    """
    # Normalize inputs: strip spaces and convert to uppercase
    symbol = symbol.strip().upper() if symbol else ""
    side = side.strip().upper() if side else ""
    order_type = order_type.strip().upper() if order_type else ""

    # Validate
    validate(symbol, side, order_type, quantity, price)

    # Log request
    _log_request(symbol, side, order_type, quantity, price)

    try:
        # Execute on Binance Client
        if order_type == "MARKET":
            raw_response = binance_client.place_market_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
            )
        else:
            raw_response = binance_client.place_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
            )

        order_id = raw_response.get("orderId")

        # Fetch details to get executedQty and avgPrice
        try:
            details = binance_client.get_order(symbol=symbol, order_id=order_id)
        except Exception:
            details = raw_response

        # Format exact required response fields:
        # { "success": true, "orderId": 123456, "status": "FILLED", "executedQty": "0.001", "avgPrice": "106234" }
        result = {
            "success": True,
            "orderId": details.get("orderId"),
            "status": details.get("status"),
            "executedQty": details.get("executedQty", "0.0"),
            "avgPrice": details.get("avgPrice", "0.0"),
            # Reused by UI/logs
            "symbol": details.get("symbol"),
            "side": details.get("side"),
            "type": details.get("type") or details.get("origType"),
            "origQty": details.get("origQty", str(quantity)),
            "time": details.get("time"),
        }

        # Log response
        _log_response(result)
        return result

    except Exception as exc:
        reason = str(exc)
        log_error(reason)
        raise exc


def close_position(symbol: str) -> dict | str:
    """
    Close open position for a symbol. Automatically detects side.

    Args:
        symbol: Trading pair.

    Returns:
        dict | str: Closing order details or "No open position." message.
    """
    symbol = symbol.strip().upper() if symbol else ""
    logger.info(f"CLOSE POSITION requested for symbol: {symbol}")
    try:
        res = binance_client.close_position(symbol)
        if isinstance(res, str):
            logger.info(f"CLOSE POSITION response: {res}")
        else:
            logger.info(f"CLOSE POSITION response: SUCCESS - OrderID: {res.get('orderId')}, Status: {res.get('status')}")
        return res
    except Exception as exc:
        logger.error(f"CLOSE POSITION failed: {exc}")
        raise exc


def positions() -> list:
    """
    Query open positions and log Unrealized PnL metrics.

    Returns:
        list: Active position risk list.
    """
    logger.info("QUERYING OPEN POSITIONS")
    try:
        pos_list = binance_client.get_positions()
        logger.info(f"POSITIONS RESPONSE: {len(pos_list)} active positions found.")
        for pos in pos_list:
            logger.info(
                f"Position: {pos['symbol']} | Side: {pos['positionSide']} | "
                f"Qty: {pos['quantity']} | PnL: {pos['unrealizedPnL']} | ROI: {pos['roi']:.2f}%"
            )
        return pos_list
    except Exception as exc:
        logger.error(f"POSITIONS QUERY failed: {exc}")
        raise exc


def account() -> dict:
    """
    Query account balances and initial/maintenance margin statistics.

    Returns:
        dict: Account summary details.
    """
    logger.info("QUERYING ACCOUNT INFO")
    try:
        info = binance_client.get_account_info()
        logger.info(
            f"ACCOUNT RESPONSE: Wallet Balance: {info['walletBalance']} | "
            f"Available: {info['availableBalance']} | Unrealized PnL: {info['totalUnrealizedPnL']}"
        )
        return info
    except Exception as exc:
        logger.error(f"ACCOUNT QUERY failed: {exc}")
        raise exc


def open_orders() -> list:
    """
    Query current open orders.

    Returns:
        list: Open order details list.
    """
    logger.info("QUERYING OPEN ORDERS")
    try:
        orders = binance_client.get_open_orders()
        logger.info(f"OPEN ORDERS RESPONSE: {len(orders)} active orders found.")
        return orders
    except Exception as exc:
        logger.error(f"OPEN ORDERS QUERY failed: {exc}")
        raise exc


def order_history(symbol: str) -> list:
    """
    Query historical orders for a symbol.

    Args:
        symbol: Trading pair.

    Returns:
        list: History details.
    """
    symbol = symbol.strip().upper() if symbol else ""
    logger.info(f"QUERYING ORDER HISTORY for symbol: {symbol}")
    try:
        hist = binance_client.get_order_history(symbol)
        logger.info(f"ORDER HISTORY RESPONSE: {len(hist)} records returned for {symbol}.")
        return hist
    except Exception as exc:
        logger.error(f"ORDER HISTORY QUERY failed: {exc}")
        raise exc


def trade_history(symbol: str) -> list:
    """
    Query executed trade history for a symbol.

    Args:
        symbol: Trading pair.

    Returns:
        list: Executed trades.
    """
    symbol = symbol.strip().upper() if symbol else ""
    logger.info(f"QUERYING TRADE HISTORY for symbol: {symbol}")
    try:
        trades = binance_client.get_trade_history(symbol)
        logger.info(f"TRADE HISTORY RESPONSE: {len(trades)} records returned for {symbol}.")
        return trades
    except Exception as exc:
        logger.error(f"TRADE HISTORY QUERY failed: {exc}")
        raise exc


def _log_request(
    symbol: str, side: str, order_type: str, quantity: float, price: float | None
) -> None:
    """Log a structured order request block."""
    price_display = str(price) if price is not None else "-"
    logger.info(
        f"\n{SEPARATOR}\n"
        f"ORDER REQUEST\n"
        f"{SEPARATOR}\n"
        f"Symbol : {symbol}\n"
        f"Side : {side}\n"
        f"Type : {order_type}\n"
        f"Quantity : {quantity}\n"
        f"Price : {price_display}\n"
        f"{SEPARATOR}"
    )


def _log_response(result: dict) -> None:
    """Log a structured order response block."""
    logger.info(
        f"\n{SEPARATOR}\n"
        f"ORDER RESPONSE\n"
        f"{SEPARATOR}\n"
        f"Order ID : {result.get('orderId')}\n"
        f"Status : {result.get('status')}\n"
        f"Executed Qty : {result.get('executedQty')}\n"
        f"Average Price : {result.get('avgPrice')}\n"
        f"{SEPARATOR}"
    )


def log_error(reason: str) -> None:
    """Log a structured error block."""
    logger.error(
        f"\n{SEPARATOR}\n"
        f"ERROR\n"
        f"{SEPARATOR}\n"
        f"Reason : {reason}\n"
        f"{SEPARATOR}"
    )
