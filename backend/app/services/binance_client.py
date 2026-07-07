"""
Binance Futures Testnet client wrapper.

Handles connection setup, health checks, order execution,
and order status query operations against the Binance Futures Testnet API.
"""

import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from app.config.settings import BINANCE_API_KEY, BINANCE_API_SECRET, BINANCE_USE_TESTNET

logger = logging.getLogger(__name__)

# Module-level client instance (initialized lazily)
_client: Client | None = None


def _get_client() -> Client:
    """
    Return the Binance client singleton, creating it on first call.

    Raises:
        RuntimeError: If connection/initialization fails.
    """
    global _client
    if _client is None:
        try:
            logger.info("Connecting to Binance Futures Testnet...")
            _client = Client(
                api_key=BINANCE_API_KEY,
                api_secret=BINANCE_API_SECRET,
                testnet=BINANCE_USE_TESTNET,
            )
            logger.info("Binance client initialized (testnet=%s)", BINANCE_USE_TESTNET)
        except Exception as exc:
            logger.error("Failed to initialize Binance client: %s", exc)
            raise RuntimeError(f"Failed to initialize Binance client: {exc}")
    return _client


def health_check() -> dict:
    """
    Ping the Binance Futures Testnet and return status.

    Returns:
        dict: Status result with keys 'status', 'exchange', and 'detail' if error.
    """
    try:
        client = _get_client()
        client.futures_ping()
        return {"status": "ok", "exchange": "Binance Futures Testnet"}
    except Exception as exc:
        logger.error("Health check failed: %s", exc)
        return {
            "status": "error",
            "exchange": "Binance Futures Testnet",
            "detail": str(exc)
        }


def place_market_order(symbol: str, side: str, quantity: float) -> dict:
    """
    Place a MARKET order on Binance Futures Testnet.

    Args:
        symbol: Trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Order quantity.

    Returns:
        dict: Raw response from Binance API.

    Raises:
        RuntimeError: If the order placement fails.
    """
    try:
        client = _get_client()
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="MARKET",
            quantity=quantity,
        )
        return response
    except BinanceAPIException as exc:
        logger.error("Binance API error on Market Order: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except (BinanceRequestException, Exception) as exc:
        logger.error("Connection error on Market Order: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def place_limit_order(symbol: str, side: str, quantity: float, price: float) -> dict:
    """
    Place a LIMIT order on Binance Futures Testnet.

    Args:
        symbol: Trading pair (e.g. BTCUSDT).
        side: BUY or SELL.
        quantity: Order quantity.
        price: Limit price.

    Returns:
        dict: Raw response from Binance API.

    Raises:
        RuntimeError: If the order placement fails.
    """
    try:
        client = _get_client()
        response = client.futures_create_order(
            symbol=symbol,
            side=side,
            type="LIMIT",
            quantity=quantity,
            price=str(price),
            timeInForce="GTC",
        )
        return response
    except BinanceAPIException as exc:
        logger.error("Binance API error on Limit Order: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except (BinanceRequestException, Exception) as exc:
        logger.error("Connection error on Limit Order: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def get_order(symbol: str, order_id: int) -> dict:
    """
    Fetch details of a placed order.

    Args:
        symbol: Trading pair.
        order_id: Order ID.

    Returns:
        dict: Order detail from Binance.

    Raises:
        RuntimeError: If fetching the order fails.
    """
    try:
        client = _get_client()
        return client.futures_get_order(symbol=symbol, orderId=order_id)
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_order: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except (BinanceRequestException, Exception) as exc:
        logger.error("Connection error on get_order: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")
