from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

from .logging_config import get_logger

logger = get_logger("client")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Wraps any error raised while talking to the Binance API."""


class BinanceFuturesTestnetClient:
    """
    Wraps binance.client.Client, pinned to the USDT-M Futures Testnet.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError(
                "API key/secret missing. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET (see README) before running the bot."
            )

        logger.debug("Initializing Binance Futures Testnet client")
        self._client = Client(api_key, api_secret, testnet=True)
        # Belt-and-braces: python-binance's testnet flag should already
        # point futures calls at testnet.binancefuture.com, but we set
        # it explicitly in case of library version differences.
        self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"

    def ping(self) -> bool:
        """Simple connectivity check against the futures testnet."""
        try:
            logger.debug("REQUEST: futures_ping()")
            self._client.futures_ping()
            logger.debug("RESPONSE: futures_ping() OK")
            return True
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Connectivity check failed: %s", exc)
            raise BinanceClientError(f"Could not reach Binance Futures Testnet: {exc}") from exc

    def get_symbol_price(self, symbol: str) -> float:
        try:
            logger.debug("REQUEST: futures_symbol_ticker(symbol=%s)", symbol)
            ticker = self._client.futures_symbol_ticker(symbol=symbol)
            logger.debug("RESPONSE: futures_symbol_ticker -> %s", ticker)
            return float(ticker["price"])
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to fetch price for %s: %s", symbol, exc)
            raise BinanceClientError(f"Failed to fetch price for {symbol}: {exc}") from exc

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: float = None,
        stop_price: float = None,
        time_in_force: str = "GTC",
    ) -> dict:
        """
        Place an order on Binance USDT-M Futures Testnet.

        order_type: 'MARKET', 'LIMIT', or 'STOP_LIMIT' (mapped to
        Binance's 'STOP' order type, which is stop-limit for futures).
        """
        params = {
            "symbol": symbol,
            "side": side,
            "quantity": quantity,
        }

        if order_type == "MARKET":
            params["type"] = "MARKET"
        elif order_type == "LIMIT":
            params["type"] = "LIMIT"
            params["price"] = price
            params["timeInForce"] = time_in_force
        elif order_type == "STOP_LIMIT":
            params["type"] = "STOP"
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = time_in_force
        else:
            raise BinanceClientError(f"Unsupported order type: {order_type}")

        logger.info("REQUEST: futures_create_order(%s)", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("RESPONSE: futures_create_order -> %s", response)
            return response
        except BinanceOrderException as exc:
            logger.error("Order rejected by Binance: %s", exc)
            raise BinanceClientError(f"Order rejected: {exc}") from exc
        except BinanceAPIException as exc:
            logger.error("Binance API error: %s", exc)
            raise BinanceClientError(f"Binance API error: {exc}") from exc
        except BinanceRequestException as exc:
            logger.error("Network/request error talking to Binance: %s", exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
        except Exception as exc:  # noqa: BLE001 - last-resort safety net
            logger.exception("Unexpected error placing order")
            raise BinanceClientError(f"Unexpected error placing order: {exc}") from exc

    def get_order_status(self, symbol: str, order_id: int) -> dict:
        try:
            logger.debug("REQUEST: futures_get_order(symbol=%s, orderId=%s)", symbol, order_id)
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.debug("RESPONSE: futures_get_order -> %s", response)
            return response
        except (BinanceAPIException, BinanceRequestException) as exc:
            logger.error("Failed to fetch order status: %s", exc)
            raise BinanceClientError(f"Failed to fetch order status: {exc}") from exc
