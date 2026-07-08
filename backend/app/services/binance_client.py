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
    connectivity = "disconnected"
    auth = "failed"
    server_time = None
    status = "error"
    detail = None

    try:
        client = _get_client()
        # Test basic connectivity (ping)
        client.futures_ping()
        connectivity = "connected"

        # Fetch server time
        time_res = client.futures_time()
        server_time = time_res.get("serverTime")

        # Test API keys authorization
        client.futures_account_balance()
        auth = "authenticated"
        status = "ok"
    except Exception as exc:
        logger.error("Health check failed: %s", exc)
        detail = str(exc)

    response = {
        "status": status,
        "exchange": "Binance Futures Testnet",
        "serverTime": server_time,
        "connectivity": connectivity,
        "apiAuthentication": auth
    }
    if detail:
        response["detail"] = detail
    return response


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


def get_account_info() -> dict:
    """
    Fetch overall account balance and margin details.

    Returns:
        dict: Account information keys matching specifications.
    """
    try:
        client = _get_client()
        acc = client.futures_account()
        return {
            "walletBalance": float(acc.get("totalWalletBalance", 0.0)),
            "availableBalance": float(acc.get("availableBalance", 0.0)),
            "totalMarginBalance": float(acc.get("totalMarginBalance", 0.0)),
            "totalUnrealizedPnL": float(acc.get("totalUnrealizedProfit", 0.0)),
            "totalInitialMargin": float(acc.get("totalInitialMargin", 0.0)),
            "totalMaintenanceMargin": float(acc.get("totalMaintMargin", 0.0)),
            "crossWalletBalance": float(acc.get("totalCrossWalletBalance", 0.0))
        }
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_account_info: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except Exception as exc:
        logger.error("Connection error on get_account_info: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def get_positions() -> list:
    """
    Fetch current open positions where positionAmt != 0.

    Returns:
        list: Filtered and calculated open position details.
    """
    try:
        client = _get_client()
        raw_positions = client.futures_position_information()
        
        # Retrieve leverage and isolated margin details from account info
        acc_info = client.futures_account()
        acc_positions = {p["symbol"]: p for p in acc_info.get("positions", [])}
        
        positions = []
        for pos in raw_positions:
            amt = float(pos.get("positionAmt", 0.0))
            if amt != 0.0:
                symbol = pos.get("symbol")
                acc_pos = acc_positions.get(symbol, {})
                
                # Fetch leverage and isolation state
                leverage = int(acc_pos.get("leverage", 1))
                isolated = acc_pos.get("isolated", False)
                margin_type = "ISOLATED" if isolated else "CROSS"
                
                unrealized_pnl = float(pos.get("unRealizedProfit", 0.0))
                entry_price = float(pos.get("entryPrice", 0.0))
                mark_price = float(pos.get("markPrice", 0.0))
                
                # Calculate ROI
                initial_margin = float(pos.get("initialMargin", 0.0))
                roi = (unrealized_pnl / initial_margin * 100.0) if initial_margin > 0.0 else 0.0
                
                # Determine side
                position_side = "LONG" if amt > 0.0 else "SHORT"
                
                positions.append({
                    "symbol": symbol,
                    "positionSide": position_side,
                    "quantity": amt,
                    "entryPrice": entry_price,
                    "markPrice": mark_price,
                    "liquidationPrice": float(pos.get("liquidationPrice", 0.0)),
                    "leverage": leverage,
                    "marginType": margin_type,
                    "unrealizedPnL": unrealized_pnl,
                    "roi": roi,
                    "positionValue": abs(amt * mark_price)
                })
        return positions
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_positions: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except Exception as exc:
        logger.error("Connection error on get_positions: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def get_open_orders() -> list:
    """
    Fetch active open orders.

    Returns:
        list: Filtered and formatted open orders.
    """
    try:
        client = _get_client()
        raw_orders = client.futures_get_open_orders()
        orders = []
        for o in raw_orders:
            orders.append({
                "orderId": o.get("orderId"),
                "symbol": o.get("symbol"),
                "type": o.get("type"),
                "side": o.get("side"),
                "quantity": float(o.get("origQty", 0.0)),
                "price": float(o.get("price", 0.0)),
                "status": o.get("status"),
                "time": o.get("time")
            })
        return orders
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_open_orders: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except Exception as exc:
        logger.error("Connection error on get_open_orders: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def get_order_history(symbol: str) -> list:
    """
    Fetch order history for a specific symbol.

    Args:
        symbol: Trading pair.

    Returns:
        list: List of historical orders.
    """
    try:
        client = _get_client()
        return client.futures_get_all_orders(symbol=symbol)
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_order_history: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except Exception as exc:
        logger.error("Connection error on get_order_history: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def get_trade_history(symbol: str) -> list:
    """
    Fetch trade history for a specific symbol.

    Args:
        symbol: Trading pair.

    Returns:
        list: List of historical trades.
    """
    try:
        client = _get_client()
        return client.futures_account_trades(symbol=symbol)
    except BinanceAPIException as exc:
        logger.error("Binance API error on get_trade_history: %s", exc.message)
        raise RuntimeError(f"Binance API Error: {exc.message}")
    except Exception as exc:
        logger.error("Connection error on get_trade_history: %s", exc)
        raise RuntimeError(f"Connection/Network Error: {exc}")


def close_position(symbol: str) -> dict | str:
    """
    Automatically detect side and close position for a symbol.

    Args:
        symbol: Trading pair.

    Returns:
        dict | str: Order response or message.
    """
    # Detect position side
    positions = get_positions()
    target_pos = None
    for p in positions:
        if p["symbol"] == symbol:
            target_pos = p
            break
            
    if not target_pos:
        return "No open position."
        
    qty = abs(target_pos["quantity"])
    if qty == 0.0:
        return "No open position."
        
    # Long positions require MARKET SELL, Short positions require MARKET BUY
    side = "SELL" if target_pos["quantity"] > 0.0 else "BUY"
    
    logger.info("Automatically closing position for %s: executing MARKET %s of size %s", symbol, side, qty)
    return place_market_order(symbol=symbol, side=side, quantity=qty)
