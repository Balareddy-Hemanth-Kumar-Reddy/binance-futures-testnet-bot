from dataclasses import dataclass
from typing import Optional

from .client import BinanceClientError, BinanceFuturesTestnetClient
from .logging_config import get_logger

logger = get_logger("orders")


@dataclass
class OrderResult:
    success: bool
    order_id: Optional[int] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    raw_response: Optional[dict] = None
    error_message: Optional[str] = None


def place_order(client: BinanceFuturesTestnetClient, params: dict) -> OrderResult:
    """
    Place an order using already-validated params (see validators.py)
    and return a normalized OrderResult.
    """
    logger.info(
        "Placing %s %s order for %s %s (price=%s, stop_price=%s)",
        params["order_type"],
        params["side"],
        params["quantity"],
        params["symbol"],
        params.get("price"),
        params.get("stop_price"),
    )

    try:
        response = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params.get("price"),
            stop_price=params.get("stop_price"),
        )
    except BinanceClientError as exc:
        logger.error("Order placement failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))

    result = OrderResult(
        success=True,
        order_id=response.get("orderId"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        raw_response=response,
    )
    logger.info(
        "Order placed successfully: orderId=%s status=%s executedQty=%s avgPrice=%s",
        result.order_id,
        result.status,
        result.executed_qty,
        result.avg_price,
    )
    return result
