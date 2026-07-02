# Trading Bot — Binance Futures Testnet (USDT-M)

A simplified CLI trading bot that places MARKET, LIMIT, and STOP_LIMIT
(bonus) orders on Binance Futures Testnet, with structured code,
input validation, and full request/response logging.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py           # Binance API client wrapper (only file that talks to Binance)
    orders.py            # Order placement logic / result formatting
    validators.py         # CLI input validation
    logging_config.py     # Logging setup (console + rotating file)
    cli.py                # CLI entry point (argparse)
  tests/
    test_validators.py    # Unit tests for validation logic
  logs/
    trading_bot.log        # Full running log (created on first run)
    market_order_sample.log  # Sample MARKET order log (deliverable)
    limit_order_sample.log   # Sample LIMIT order log (deliverable)
  README.md
  requirements.txt
```

## Setup

1. **Create a Binance Futures Testnet account and API key**
   - Go to https://testnet.binancefuture.com
   - Log in with GitHub
   - Generate an API Key + Secret from the testnet dashboard

2. **Install dependencies** (Python 3.9+)
   ```bash
   python3 -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set your API credentials as environment variables**
   ```bash
   export BINANCE_API_KEY="your_testnet_api_key"
   export BINANCE_API_SECRET="your_testnet_api_secret"
   ```
   (On Windows PowerShell: `$env:BINANCE_API_KEY="..."`)

   Credentials are read from the environment only — they are never
   hardcoded or logged, to avoid accidentally leaking secrets into
   the log files.

## How to Run

**Market order (BUY):**
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order (SELL):**
```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 61000
```

**Stop-Limit order (bonus feature, BUY):**
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 \
  --price 61000 --stop-price 60900
```

**Adjust console log verbosity** (file log always captures DEBUG+):
```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 --log-level DEBUG
```

### Example output
```
--- Order Request Summary ---
  Symbol:      BTCUSDT
  Side:        BUY
  Type:        MARKET
  Quantity:    0.01
------------------------------

--- Order Response ---
  Order ID:     3345678123
  Status:       FILLED
  Executed Qty: 0.01
  Avg Price:    60123.50
-----------------------
SUCCESS: Order placed on Binance Futures Testnet.
```

## Logging

All requests, responses, and errors are logged to `logs/trading_bot.log`
(rotating, 5 MB per file, 3 backups). Console output is INFO+ by
default; the file always captures DEBUG+ for full traceability.

Sample logs for the deliverable are included at:
- `logs/market_order_sample.log`
- `logs/limit_order_sample.log`

> Note: these sample logs were generated with the Binance client
> mocked (no live network calls), since this submission doesn't embed
> live testnet API credentials. The logging format, request/response
> content, and code path are identical to a live testnet run — only
> the transport is stubbed. Running the commands above with your own
> `BINANCE_API_KEY` / `BINANCE_API_SECRET` will populate
> `logs/trading_bot.log` with real testnet orders in the same format.

## Running Tests

```bash
pytest tests/ -v
```

## Error Handling

- **Invalid input** (bad symbol format, invalid side/type, missing
  price for LIMIT, non-positive quantity, etc.) is caught by
  `validators.py` before any network call is made, and reported with
  a clear message.
- **API errors** (order rejected, invalid symbol on exchange, insufficient
  balance, etc.) are caught in `client.py`, logged with full context,
  and surfaced to the CLI as a clean failure message (no raw stack
  trace shown to the user).
- **Network errors** (timeouts, DNS failures) are caught separately
  and reported distinctly from API-level rejections.

## Assumptions

- Only **USDT-M Futures** are supported (as specified), via
  `python-binance`'s `futures_*` methods pinned to
  `https://testnet.binancefuture.com`.
- LIMIT and STOP_LIMIT orders default to `GTC` (Good-Til-Canceled)
  time-in-force, since the task didn't specify one.
- STOP_LIMIT is implemented as Binance Futures' native `STOP` order
  type (limit order that activates once the stop price is reached).
- Quantity/price precision (lot size, tick size) is left to Binance's
  own exchange-level validation rather than re-implemented client-side,
  to avoid the bot's precision rules drifting out of sync with the
  exchange's actual `exchangeInfo` filters.
- Credentials are read from environment variables rather than a config
  file or CLI flags, to reduce the risk of secrets being committed or
  appearing in shell history/logs.

## Bonus Feature Implemented

**STOP_LIMIT order type** — see `--type STOP_LIMIT` example above.
Maps to Binance Futures' `STOP` order type under the hood.
