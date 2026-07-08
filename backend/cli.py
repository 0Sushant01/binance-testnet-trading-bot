#!/usr/bin/env python3
"""
Command Line Interface for placing orders on Binance Futures Testnet.

This is the PRIMARY interface required by the assignment.
It collects parameters via argparse, validates them, prints a summary,
asks for user confirmation (Y/N), executes via order_service, and prints
the result.
"""

import argparse
import sys
import logging
from app.config.logging_config import setup_logging
from app.services import order_service

logger = logging.getLogger(__name__)

# Separator matching the prompt's layout
SEPARATOR = "=" * 36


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


def main() -> None:
    """Parse inputs, validate, prompt for confirmation, and run order placement."""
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
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL", "buy", "sell"],
        help="Order side",
    )
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type",
    )
    parser.add_argument(
        "--quantity", required=True, type=float, help="Order quantity (must be > 0)"
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Limit price (required for LIMIT orders)",
    )

    args = parser.parse_args()

    # Initialize rotating file logger and console output logger
    setup_logging()

    # Normalize values for output validation and matching services expectation
    symbol = args.symbol.strip().upper() if args.symbol else ""
    side = args.side.strip().upper() if args.side else ""
    order_type = args.order_type.strip().upper() if args.order_type else ""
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
