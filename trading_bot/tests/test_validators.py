import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from bot.validators import ValidationError, validate_order_params


def test_valid_market_order():
    params = validate_order_params("btcusdt", "buy", "market", "0.01")
    assert params == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01,
        "price": None,
        "stop_price": None,
    }


def test_valid_limit_order():
    params = validate_order_params("BTCUSDT", "SELL", "LIMIT", "0.01", price="61000")
    assert params["price"] == 61000.0
    assert params["order_type"] == "LIMIT"


def test_invalid_side():
    with pytest.raises(ValidationError):
        validate_order_params("BTCUSDT", "HOLD", "MARKET", "0.01")


def test_invalid_symbol():
    with pytest.raises(ValidationError):
        validate_order_params("BTC", "BUY", "MARKET", "0.01")


def test_limit_requires_price():
    with pytest.raises(ValidationError):
        validate_order_params("BTCUSDT", "BUY", "LIMIT", "0.01")


def test_negative_quantity_rejected():
    with pytest.raises(ValidationError):
        validate_order_params("BTCUSDT", "BUY", "MARKET", "-1")


def test_stop_limit_requires_stop_price():
    with pytest.raises(ValidationError):
        validate_order_params("BTCUSDT", "BUY", "STOP_LIMIT", "0.01", price="61000")


def test_valid_stop_limit_order():
    params = validate_order_params(
        "BTCUSDT", "BUY", "STOP_LIMIT", "0.01", price="61000", stop_price="60900"
    )
    assert params["stop_price"] == 60900.0
