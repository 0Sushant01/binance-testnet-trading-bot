# Binance Futures Testnet Trading Bot

A production-quality trading bot for placing Market and Limit orders on the **Binance USDT-M Futures Testnet**. Built with Python, FastAPI, and a lightweight HTML frontend.

---

## Features

- Place **Market** and **Limit** orders (BUY / SELL)
- **CLI interface** (primary) using `argparse`
- **Web interface** (bonus) using FastAPI + vanilla HTML/CSS/JS
- Input validation with clear error messages
- Structured logging to `logs/trading.log`
- Graceful exception handling (no stack traces exposed to users)
- Clean, modular, and extensible architecture

---

## Architecture

```
CLI (argparse)  ──┐
                  ├──► order_service ──► binance_client ──► Binance Futures Testnet
FastAPI Route   ──┘
                         │
                   HTML Frontend
                     (Bonus)
```

---

## Folder Structure

```
binance-testnet-trading-bot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # FastAPI endpoints
│   │   ├── config/
│   │   │   ├── settings.py        # Environment config
│   │   │   └── logging_config.py  # Logging setup
│   │   ├── models/
│   │   │   └── order.py           # Pydantic request model
│   │   └── services/
│   │       ├── binance_client.py  # Binance API wrapper
│   │       └── order_service.py   # Core business logic
│   ├── cli.py                     # CLI entry point (REQUIRED)
│   ├── main.py                    # FastAPI entry point (BONUS)
│   ├── logs/                      # Log files (gitignored)
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── .gitignore
```

---

## Technology Stack

| Layer     | Technology                      |
|-----------|---------------------------------|
| Language  | Python 3.11+                    |
| Framework | FastAPI + Uvicorn               |
| Exchange  | python-binance (Futures Testnet)|
| Config    | python-dotenv                   |
| Validation| Pydantic (API) + pure Python    |
| Frontend  | HTML5, CSS3, Vanilla JavaScript |

---

## Installation

```bash
cd backend
pip install -r requirements.txt
```

---

## Environment Setup

```bash
cp .env.example .env
```

Edit `.env` and add your **Binance Futures Testnet** API credentials:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

Get your keys from: https://testnet.binancefuture.com/

---

## Run CLI (Primary Interface)

```bash
cd backend

# Market order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

**Example Output:**

```
================================================
  ORDER SUMMARY
================================================
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.001
  Price    : -
================================================

  ✓ SUCCESS
================================================
  Order ID      : 123456789
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : FILLED
  Executed Qty  : 0.001
  Original Qty  : 0.001
  Average Price : 106234.50
  Time          : 1720000000000
================================================
```

---

## Run Web Server (Bonus)

```bash
cd backend
python main.py
```

- **Frontend**: http://localhost:8000/
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## API Reference

### `GET /health`

```json
{ "status": "ok", "exchange": "Binance Futures Testnet" }
```

### `POST /api/orders`

**Request:**
```json
{
  "symbol": "BTCUSDT",
  "side": "BUY",
  "orderType": "MARKET",
  "quantity": 0.001,
  "price": null
}
```

**Response:**
```json
{
  "success": true,
  "orderId": 123456789,
  "symbol": "BTCUSDT",
  "side": "BUY",
  "type": "MARKET",
  "status": "FILLED",
  "executedQty": "0.001",
  "avgPrice": "106234.50",
  "origQty": "0.001",
  "time": 1720000000000
}
```

---

## Logging

All activity is logged to `backend/logs/trading.log`:

```
2026-07-07 18:00:00 | INFO     | Logging initialized → /path/to/logs/trading.log
2026-07-07 18:00:01 | INFO     |
================================================
  ORDER REQUEST
================================================
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.001
  Price    : -
================================================
```

---

## Known Limitations

- Connects **only** to Binance Futures Testnet (no live trading).
- No authentication or user management.
- No database — orders are not persisted.
- No WebSocket streaming.

---

## Future Improvements

- Stop-Loss, Take-Profit, and OCO orders
- Trade history with database persistence
- User authentication
- Risk management module
- Strategy engine (TWAP, Grid Trading)
- Real-time WebSocket price feeds
- Docker containerization
