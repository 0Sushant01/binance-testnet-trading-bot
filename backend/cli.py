#!/usr/bin/env python3
"""
Command Line Interface for placing orders on Binance Futures Testnet.

This is the PRIMARY interface required by the assignment.
It uses argparse to collect user inputs, delegates to order_service
for validation and execution, and prints a formatted ASCII summary.

Usage:
    cd backend
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
"""

import argparse
import sys
import logging
from app.config.logging_config import setup_logging
from app.services import order_service

logger = logging.getLogger(__name__)

SEPARATOR = "=" * 48


def print_order_summary(symbol: str, side: str, order_type: str, quantity: float, price: float | None) -> None:
    """Print a formatted order request summary to stdout."""
    price_display = str(price) if price is not None else "-"
    print(f"\n{SEPARATOR}")
    print("  ORDER SUMMARY")
    print(SEPARATOR)
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")
    print(f"  Price    : {price_display}")
    print(SEPARATOR)


def print_success(result: dict) -> None:
    """Print a formatted success response to stdout."""
    print(f"\n  ✓ SUCCESS")
    print(SEPARATOR)
    print(f"  Order ID      : {result.get('orderId')}")
    print(f"  Symbol        : {result.get('symbol')}")
    print(f"  Side          : {result.get('side')}")
    print(f"  Type          : {result.get('type')}")
    print(f"  Status        : {result.get('status')}")
    print(f"  Executed Qty  : {result.get('executedQty')}")
    print(f"  Original Qty  : {result.get('origQty')}")
    print(f"  Average Price : {result.get('avgPrice')}")
    print(f"  Time          : {result.get('time')}")
    print(SEPARATOR)


def print_error(message: str) -> None:
    """Print a formatted error message to stdout."""
    print(f"\n  ✗ ERROR")
    print(SEPARATOR)
    print(f"  {message}")
    print(SEPARATOR)


def main() -> None:
    """Parse CLI arguments and place an order."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot — CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001\n"
            "  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.05 --price 3500\n"
        ),
    )
    parser.add_argument("--symbol", required=True, help="Trading pair (e.g. BTCUSDT)")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument("--type", required=True, dest="order_type", choices=["MARKET", "LIMIT", "market", "limit"], help="Order type")
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity (must be > 0)")
    parser.add_argument("--price", type=float, default=None, help="Limit price (required for LIMIT orders)")

    args = parser.parse_args()

    # Initialize logging
    setup_logging()

    # Normalize
    symbol = args.symbol.strip().upper()
    side = args.side.strip().upper()
    order_type = args.order_type.strip().upper()
    quantity = args.quantity
    price = args.price

    # Print the request summary
    print_order_summary(symbol, side, order_type, quantity, price)

    # Execute the order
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
        logger.warning("Validation error: %s", exc)
        print_error(str(exc))
        sys.exit(1)

    except Exception as exc:
        logger.exception("Order failed")
        print_error(str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
