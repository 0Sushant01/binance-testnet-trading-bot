#!/usr/bin/env python3
"""
Command Line Interface for the Binance Futures Testnet Trading Terminal.

Acts as the primary product interface supporting both place_order workflows
and terminal subcommands like account status, active positions, open orders,
order history, trade history, and automatic position closure.
"""

import argparse
import sys
import logging
from app.config.logging_config import setup_logging
from app.services import order_service

logger = logging.getLogger(__name__)

SEPARATOR = "=" * 36
LARGE_SEPARATOR = "=" * 42


def print_order_summary(
    symbol: str, side: str, order_type: str, quantity: float, price: float | None
) -> None:
    """Print the order details to stdout."""
    price_display = str(price) if price is not None else "-"
    print(SEPARATOR)
    print("ORDER SUMMARY")
    print(SEPARATOR)
    print(f"Symbol   : {symbol}")
    print(f"Side     : {side}")
    print(f"Type     : {order_type}")
    print(f"Quantity : {quantity}")
    print(f"Price    : {price_display}")
    print(SEPARATOR)


def print_success(result: dict) -> None:
    """Print successful order execution details to stdout."""
    print(SEPARATOR)
    print("SUCCESS")
    print(SEPARATOR)
    print(f"Order ID      : {result.get('orderId')}")
    print(f"Status        : {result.get('status')}")
    print(f"Executed Qty  : {result.get('executedQty')}")
    print(f"Average Price : {result.get('avgPrice')}")
    print(SEPARATOR)


def print_failed(reason: str) -> None:
    """Print failed order execution details to stdout."""
    print(SEPARATOR)
    print("FAILED")
    print(SEPARATOR)
    print(f"Reason : {reason}")
    print(SEPARATOR)


def run_account() -> None:
    """Query and display account margins and balances."""
    try:
        info = order_service.account()
        print(LARGE_SEPARATOR)
        print("ACCOUNT")
        print(LARGE_SEPARATOR)
        print(f"Wallet Balance    : {info['walletBalance']:.2f} USDT")
        print(f"Available Balance : {info['availableBalance']:.2f} USDT")
        print(f"Margin Balance    : {info['totalMarginBalance']:.2f} USDT")
        print(f"Unrealized PnL    : {info['totalUnrealizedPnL']:.2f} USDT")
        print(LARGE_SEPARATOR)
    except Exception as exc:
        print_failed(f"Failed to query account info: {exc}")
        sys.exit(1)


def run_positions() -> None:
    """Query and display open position details."""
    try:
        pos_list = order_service.positions()
        if not pos_list:
            print("No open positions.")
            return
            
        print(LARGE_SEPARATOR)
        print("OPEN POSITIONS")
        print(LARGE_SEPARATOR)
        for pos in pos_list:
            roi_display = f"{pos['roi']:.2f}%"
            print(f"Symbol   : {pos['symbol']}")
            print(f"Side     : {pos['positionSide']}")
            print(f"Qty      : {pos['quantity']}")
            print(f"Entry    : {pos['entryPrice']}")
            print(f"Mark     : {pos['markPrice']}")
            print(f"PnL      : {pos['unrealizedPnL']:.2f} USDT")
            print(f"ROI      : {roi_display}")
            print(f"Leverage : {pos['leverage']}x ({pos['marginType']})")
            print("-" * 42)
        print(LARGE_SEPARATOR)
    except Exception as exc:
        print_failed(f"Failed to query positions: {exc}")
        sys.exit(1)


def run_open_orders() -> None:
    """Query and display current open orders."""
    try:
        orders = order_service.open_orders()
        if not orders:
            print("No open orders.")
            return
            
        print(LARGE_SEPARATOR)
        print("OPEN ORDERS")
        print(LARGE_SEPARATOR)
        for o in orders:
            print(f"Order ID : {o['orderId']}")
            print(f"Symbol   : {o['symbol']}")
            print(f"Side     : {o['side']}")
            print(f"Type     : {o['type']}")
            print(f"Qty      : {o['quantity']}")
            print(f"Price    : {o['price']}")
            print(f"Status   : {o['status']}")
            print("-" * 42)
        print(LARGE_SEPARATOR)
    except Exception as exc:
        print_failed(f"Failed to query open orders: {exc}")
        sys.exit(1)


def run_trades(symbol: str) -> None:
    """Query and display trade history for a symbol."""
    try:
        symbol = symbol.strip().upper()
        trades = order_service.trade_history(symbol)
        if not trades:
            print(f"No trade history found for {symbol}.")
            return
            
        print(LARGE_SEPARATOR)
        print(f"TRADE HISTORY: {symbol}")
        print(LARGE_SEPARATOR)
        # Display the 10 most recent trades
        for t in trades[-10:]:
            realized_pnl = float(t.get("realizedPnl", 0.0))
            print(f"ID           : {t.get('id')}")
            print(f"Price        : {t.get('price')}")
            print(f"Qty          : {t.get('qty')}")
            print(f"Realized PnL : {realized_pnl:.2f} USDT")
            print(f"Commission   : {t.get('commission')} {t.get('commissionAsset')}")
            print(f"Time         : {t.get('time')}")
            print("-" * 42)
        print(LARGE_SEPARATOR)
    except Exception as exc:
        print_failed(f"Failed to query trade history: {exc}")
        sys.exit(1)


def run_orders(symbol: str) -> None:
    """Query and display order history for a symbol."""
    try:
        symbol = symbol.strip().upper()
        hist = order_service.order_history(symbol)
        if not hist:
            print(f"No order history found for {symbol}.")
            return
            
        print(LARGE_SEPARATOR)
        print(f"ORDER HISTORY: {symbol}")
        print(LARGE_SEPARATOR)
        # Display the 10 most recent orders
        for o in hist[-10:]:
            print(f"Order ID : {o.get('orderId')}")
            print(f"Side     : {o.get('side')}")
            print(f"Type     : {o.get('type')}")
            print(f"Price    : {o.get('price')}")
            print(f"Qty      : {o.get('origQty')}")
            print(f"Status   : {o.get('status')}")
            print(f"Time     : {o.get('time')}")
            print("-" * 42)
        print(LARGE_SEPARATOR)
    except Exception as exc:
        print_failed(f"Failed to query order history: {exc}")
        sys.exit(1)


def run_close(symbol: str) -> None:
    """Close position for a symbol after user confirmation."""
    symbol = symbol.strip().upper()
    try:
        positions = order_service.positions()
        target_pos = None
        for p in positions:
            if p["symbol"].upper() == symbol:
                target_pos = p
                break
                
        if not target_pos or abs(target_pos["quantity"]) == 0.0:
            print(f"No open position found for {symbol}.")
            return
            
        qty = abs(target_pos["quantity"])
        side = "SELL" if target_pos["quantity"] > 0.0 else "BUY"
        
        print(LARGE_SEPARATOR)
        print("CLOSE POSITION PREVIEW")
        print(LARGE_SEPARATOR)
        print(f"Symbol   : {symbol}")
        print(f"Side     : {target_pos['positionSide']}")
        print(f"Size     : {qty}")
        print(f"Action   : MARKET {side}")
        print(LARGE_SEPARATOR)
        
        user_choice = input("Close position? (Y/N): ").strip().upper()
        if user_choice not in ("Y", "YES"):
            print("Operation cancelled.")
            return
            
        res = order_service.close_position(symbol)
        if isinstance(res, str):
            print_failed(res)
        else:
            print_success(res)
    except Exception as exc:
        print_failed(str(exc))
        sys.exit(1)


def main() -> None:
    """Parse inputs, validate parameters, and coordinate execution."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot — CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Commands:\n"
            "  account               Get account balances & margins\n"
            "  positions             Get active position statuses\n"
            "  open-orders           Get active open orders list\n"
            "  trades <symbol>       Get trade history for symbol\n"
            "  orders <symbol>       Get order history for symbol\n"
            "  close <symbol>        Close an active position\n\n"
            "Examples:\n"
            "  python cli.py account\n"
            "  python cli.py positions\n"
            "  python cli.py trades BTCUSDT\n"
            "  python cli.py close BTCUSDT\n"
            "  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001\n"
        ),
    )
    # Positional commands
    parser.add_argument(
        "command",
        nargs="?",
        choices=["account", "positions", "open-orders", "trades", "orders", "close"],
        help="Positional terminal command to run",
    )
    # Parameters for trades / orders / close positional commands
    parser.add_argument(
        "symbol_param",
        nargs="?",
        help="Trading pair parameter for trades/orders/close commands",
    )

    # Optional arguments for placing orders
    parser.add_argument("--symbol", help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument(
        "--side",
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side",
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type",
    )
    parser.add_argument(
        "--quantity", type=float, help="Order quantity (must be > 0)"
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit price (required for LIMIT orders)",
    )

    args = parser.parse_args()

    # Initialize log configurations
    setup_logging()

    # Route based on positional command
    if args.command:
        if args.command == "account":
            run_account()
        elif args.command == "positions":
            run_positions()
        elif args.command == "open-orders":
            run_open_orders()
        elif args.command == "trades":
            if not args.symbol_param:
                parser.error("trades command requires a symbol parameter (e.g. trades BTCUSDT).")
            run_trades(args.symbol_param)
        elif args.command == "orders":
            if not args.symbol_param:
                parser.error("orders command requires a symbol parameter (e.g. orders BTCUSDT).")
            run_orders(args.symbol_param)
        elif args.command == "close":
            if not args.symbol_param:
                parser.error("close command requires a symbol parameter (e.g. close BTCUSDT).")
            run_close(args.symbol_param)
        sys.exit(0)

    # Enforce required arguments if no positional command is provided (place_order flow)
    if not args.symbol or not args.side or not args.order_type or args.quantity is None:
        parser.error(
            "Placing an order requires --symbol, --side, --type, and --quantity parameters."
        )

    # Normalize values for place_order execution
    symbol = args.symbol.strip().upper()
    side = args.side.strip().upper()
    order_type = args.order_type.strip().upper()
    quantity = args.quantity
    price = args.price

    # Display Order Summary first
    print_order_summary(symbol, side, order_type, quantity, price)

    # Prompt user for confirmation before executing order
    try:
        user_choice = input("Proceed? (Y/N): ").strip().upper()
        if user_choice not in ("Y", "YES"):
            print("Order cancelled.")
            sys.exit(0)
    except (KeyboardInterrupt, EOFError):
        print("\nOrder cancelled.")
        sys.exit(0)

    # Execute trade
    try:
        result = order_service.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        print_success(result)
    except ValueError as exc:
        logger.warning("CLI validation error: %s", exc)
        print_failed(str(exc))
        sys.exit(1)
    except Exception as exc:
        logger.error("CLI trade execution failed: %s", exc)
        print_failed(str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
