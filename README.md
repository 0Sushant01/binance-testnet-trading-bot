# Binance Futures Testnet Trading Terminal

A simple, clean, and production-ready Python backend application to place Market and Limit orders on the Binance USDT-M Futures Testnet. It features a robust Command Line Interface (CLI) and a lightweight Single Page Application (SPA) web dashboard served via FastAPI.

---

## Features

- **Primary CLI Interface**: Full trading interface via command line with confirmation prompts and formatted summaries.
- **Single Page Application (SPA) Web Interface**: Modern, fully dynamic single-page web terminal served on `/` with zero page reloads or layout overlaps.
- **Pure-Python Validation**: Validates symbol formats, trade sides, order types, and values directly in the service layer.
- **USDT-M Futures Testnet Integration**: Communicates with the Binance Futures Testnet matching engines using `python-binance`.
- **ASCII Request & Response Logging**: Outputs clean, readable multiline trading records to a rotating log file.
- **Comprehensive Error Handling**: Intercepts network disconnects, time-outs, and exchange API exceptions to return clear descriptions without tracebacks.

---

## Technology Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn, python-binance, python-dotenv, Pydantic (REST API payload validation only)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Single Page Application architecture with no external framework dependencies)
- **Configuration**: `.env` configuration file
- **Logging**: Python's logging module with `RotatingFileHandler`

---

## Folder Structure

```text
binance-testnet-trading-bot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # FastAPI routes (health check, orders, trades, account)
│   │   ├── config/
│   │   │   ├── settings.py        # Environment variables & constants
│   │   │   └── logging_config.py  # Logging configuration
│   │   ├── models/
│   │   │   └── order.py           # Pydantic OrderRequest validation model
│   │   └── services/
│   │       ├── binance_client.py  # Binance API client integration
│   │       └── order_service.py   # Core service layer & validations
│   ├── cli.py                     # Primary CLI execution script
│   ├── main.py                    # Web server entry point
│   ├── logs/                      # Log directory (contains trading.log)
│   ├── requirements.txt           # Python dependency file
│   └── .env.example               # Config template file
├── frontend/
│   ├── index.html                 # Main SPA HTML structure
│   ├── style.css                  # Clean UI CSS layout
│   └── script.js                  # Dynamic SPA router, views renderer & request handler
├── .gitignore                     # Git ignore rules
└── README.md                      # Project documentation (this file)
```

---

## Prerequisites

- Python 3.11+
- Internet connection (to query Binance Futures Testnet)
- Binance Futures Testnet API Key & Secret Key

---

## Setup Instructions

### 1. Clone Repository

Ensure you have cloned this repository locally.

### 2. Create Virtual Environment

Create a virtual environment at the root of the project:

**Linux/macOS:**
```bash
python3 -m venv backend/.venv
```

**Windows:**
```cmd
python -m venv backend/.venv
```

### 3. Activate Virtual Environment

**Linux/macOS:**
```bash
source backend/.venv/bin/activate
```

**Windows:**
```cmd
backend\.venv\Scripts\activate
```

### 4. Install Dependencies

Update `pip` to the latest version and install the required libraries:

```bash
pip install -U pip
pip install -r backend/requirements.txt
```

### 5. Configure `.env`

Copy `.env.example` inside `backend/` to create your local configuration:

```bash
cp backend/.env.example backend/.env
```

Open `backend/.env` and fill in your Binance Futures Testnet API Key and Secret Key:

```env
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
```

Get your keys from: https://testnet.binancefuture.com/

---

## Usage

### Run CLI (Primary Interface)

Launch the primary interface by specifying symbol, trade side, order type, quantity, and optional price:

```bash
# Place a Market BUY order
python backend/cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Place a Limit SELL order (requires --price)
python backend/cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000.50

# Check account balances & margins
python backend/cli.py account

# Check active positions risk
python backend/cli.py positions

# Check active open orders
python backend/cli.py open-orders

# Check order placement history
python backend/cli.py orders BTCUSDT

# Check trade executions history
python backend/cli.py trades BTCUSDT

# Automatically close open position
python backend/cli.py close BTCUSDT
```

#### Example CLI Request & Confirmation Output

```
====================================
ORDER SUMMARY
====================================
Symbol   : BTCUSDT
Side     : BUY
Type     : MARKET
Quantity : 0.001
Price    : -
====================================
Proceed? (Y/N): Y
```

#### Example CLI Success Response Output

```
====================================
SUCCESS
====================================
Order ID      : 20050763132
Status        : FILLED
Executed Qty  : 0.0010
Average Price : 62850.000000
====================================
```

#### Example CLI Error Output

```
====================================
FAILED
====================================
Reason : Price is required and must be > 0 for LIMIT orders. Got: None
====================================
```

### Run FastAPI Server (Bonus Web UI Backend)

Start the Uvicorn web server to handle REST endpoints and serve static frontend code:

```bash
python backend/main.py
```

- **Web UI URL**: [http://localhost:8000/](http://localhost:8000/)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)

### Open Web UI

Access [http://localhost:8000/](http://localhost:8000/) in your web browser. 

The web application functions as a **Single Page Application (SPA)**:
- **Welcome Screen**: Displayed initially on load without auto-fetching.
- **Dashboard**: Click to replace content with live wallet balance, available balance, margin balance, PnL, open position counts, open order counts, and health status.
- **Place Order**: Submit new MARKET/LIMIT orders. Includes dynamic price disabling based on selected type.
- **Positions**: Monitor open risk positions with dynamic ROI calculations and one-click position closures.
- **Open Orders**: Track all active open limit orders.
- **Trade History**: Search and filter trade history by symbol.
- **Account**: Detailed maintenance margin, initial margin, and wallet statistics.

---

## Health Endpoint

Provides verification that the bot can connect to the Binance matching engines.

**Request:**
`GET /health`

**Successful Response:**
```json
{
  "status": "ok",
  "exchange": "Binance Futures Testnet",
  "serverTime": 1720000000000,
  "connectivity": "connected",
  "apiAuthentication": "authenticated"
}
```

---

## Logs

All validation requests, active position queries, and close requests are logged directly to `backend/logs/trading.log`. It automatically rotates once file size reaches 10MB.

### Example Logs in `trading.log`

```text
2026-07-08 13:46:02 | INFO     | 
==================================================
ORDER REQUEST
==================================================
Symbol : BTCUSDT
Side : SELL
Type : MARKET
Quantity : 0.001
Price : -
==================================================
2026-07-08 13:46:04 | INFO     | 
==================================================
ORDER RESPONSE
==================================================
Order ID : 20054443111
Status : FILLED
Executed Qty : 0.0010
Average Price : 62802.800000
==================================================
```

---

## Validation Rules

- **Symbol**: Must not be empty, spaces are stripped, normalized to uppercase.
- **Side**: Must be exactly `BUY` or `SELL` (case-insensitive on CLI/API inputs, normalized to uppercase).
- **Order Type**: Must be exactly `MARKET` or `LIMIT` (normalized to uppercase).
- **Quantity**: Must be a numeric value strictly greater than 0.
- **Price**: Strictly required and must be greater than 0 if type is `LIMIT`. Must be null/empty for `MARKET`.

---

## Error Handling

- **Validation Failures**: Handled directly in `order_service.py` with custom error strings.
- **Binance API Errors**: Captured via `BinanceAPIException` and wrapped inside clear error summaries.
- **Network / Timeout Failures**: Captured via `BinanceRequestException` or general network timeouts, preventing traceback leakage.

---

## Assignment Requirements Covered

- [x] Connect to Binance Futures Testnet
- [x] Place MARKET orders
- [x] Place LIMIT orders
- [x] Support BUY and SELL sides
- [x] Validate inputs strictly before API transmission
- [x] Clear ASCII summary & response output
- [x] Unified order service layer shared by CLI and FastAPI
- [x] Clean error messages without stack traces on standard output
- [x] Detailed logging with rotating files
- [x] Dynamic SPA Web Terminal interface
