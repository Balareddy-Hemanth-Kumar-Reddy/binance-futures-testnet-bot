import argparse
import os
import sys

from .client import BinanceClientError, BinanceFuturesTestnetClient
from .logging_config import get_logger, setup_logging
from .orders import place_order
from .validators import ValidationError, validate_order_params

logger = get_logger("cli")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Simplified trading bot for Binance Futures Testnet (USDT-M).",
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", default=None, help="Limit price (required for LIMIT/STOP_LIMIT)")
    parser.add_argument(
        "--stop-price", default=None, dest="stop_price", help="Stop trigger price (required for STOP_LIMIT)"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Console log verbosity (file log always captures DEBUG+)",
    )
    return parser


def print_order_summary(params: dict) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol:      {params['symbol']}")
    print(f"  Side:        {params['side']}")
    print(f"  Type:        {params['order_type']}")
    print(f"  Quantity:    {params['quantity']}")
    if params.get("price") is not None:
        print(f"  Price:       {params['price']}")
    if params.get("stop_price") is not None:
        print(f"  Stop Price:  {params['stop_price']}")
    print("------------------------------\n")


def print_order_result(result) -> None:
    if result.success:
        print("--- Order Response ---")
        print(f"  Order ID:     {result.order_id}")
        print(f"  Status:       {result.status}")
        print(f"  Executed Qty: {result.executed_qty}")
        print(f"  Avg Price:    {result.avg_price}")
        print("-----------------------")
        print("SUCCESS: Order placed on Binance Futures Testnet.\n")
    else:
        print("--- Order Failed ---")
        print(f"  Reason: {result.error_message}")
        print("---------------------")
        print("FAILURE: Order was not placed.\n")


def main(argv=None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    logger_root = setup_logging(log_level=args.log_level)

    # 1. Validate input
    try:
        params = validate_order_params(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger_root.error("Validation error: %s", exc)
        print(f"Invalid input: {exc}")
        return 1

    print_order_summary(params)

    # 2. Build client from environment credentials
    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")

    try:
        client = BinanceFuturesTestnetClient(api_key, api_secret)
    except BinanceClientError as exc:
        logger_root.error("Client initialization failed: %s", exc)
        print(f"Configuration error: {exc}")
        return 1

    # 3. Place the order
    try:
        result = place_order(client, params)
    except Exception as exc:  # noqa: BLE001 - guarantee a clean CLI exit
        logger_root.exception("Unexpected error during order placement")
        print(f"Unexpected error: {exc}")
        return 1

    print_order_result(result)
    return 0 if result.success else 1


if __name__ == "__main__":
    sys.exit(main())
