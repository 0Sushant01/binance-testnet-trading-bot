# Binance Futures Testnet Trading Bot

A simple, clean, and production-ready Python backend application to place Market and Limit orders on the Binance USDT-M Futures Testnet. It features a robust Command Line Interface (CLI) as its primary product and a lightweight vanilla HTML/CSS/JS web dashboard served via FastAPI as a bonus feature.

---

## Features

- **Primary CLI Interface**: Full trading interface via command line with confirmation prompts and formatted summaries.
- **Bonus Web Interface**: Lightweight, single-page interface with real-time fields and toggle capabilities.
- **Pure-Python Validation**: Validates symbol formats, trade sides, order types, and values directly in the service layer.
- **USDT-M Futures Testnet Integration**: Communicates with the Binance Futures Testnet matching engines using `python-binance`.
- **ASCII Request & Response Logging**: Outputs clean, readable multiline trading records to a rotating log file.
- **Comprehensive Error Handling**: Intercepts network disconnects, time-outs, and exchange API exceptions to return clear descriptions without tracebacks.

---

## Technology Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn, python-binance, python-dotenv, Pydantic (REST API payload validation only)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (No libraries or frameworks)
- **Configuration**: `.env` configuration file
- **Logging**: Python's logging module with `RotatingFileHandler`

---

## Folder Structure

```text
binance-testnet-trading-bot/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # FastAPI routes (health check, orders)
│   │   ├── config/
│   │   │   ├── settings.py        # Environment variables & constants
│   │   │   └── logging_config.py  # Logging configuration
│   │   ├── models/
│   │   │   └── order.py           # Pydantic OrderRequest validation model
│   │   └── services/
│   │       ├── binance_client.py  # Binance API client client integration
│   │       └── order_service.py   # Core service layer & validations
│   ├── cli.py                     # Primary CLI execution script
│   ├── main.py                    # Web server entry point
│   ├── logs/                      # Log directory (contains trading.log)
│   ├── requirements.txt           # Python dependency file
│   ├── .env.example               # Config template file
│   └── README.md                  # Project documentation
├── frontend/
│   ├── index.html                 # Lightweight trading interface markup
│   ├── style.css                  # Core clean CSS layout
│   └── script.js                  # Request handler & toggles
└── .gitignore                     # Git ignore rules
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

Navigate to the `backend` folder and create a virtual environment:

**Linux/macOS:**
```bash
cd backend
python3 -m venv .venv
```

**Windows:**
```cmd
cd backend
python -m venv .venv
```

### 3. Activate Virtual Environment

**Linux/macOS:**
```bash
source .venv/bin/activate
```

**Windows:**
```cmd
.venv\Scripts\activate
```

### 4. Install Dependencies

Update `pip` to the latest version and install the required libraries:

```bash
pip install -U pip
pip install -r requirements.txt
```

### 5. Configure `.env`

Copy `.env.example` to create your local configuration:

```bash
cp .env.example .env
```

Open `.env` and fill in your Binance Futures Testnet API Key and Secret Key:

```env
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
```

---

## Usage

### Run CLI (Primary Interface)

Launch the primary interface by specifying symbol, trade side, order type, quantity, and optional price:

```bash
# Place a Market BUY order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Place a Limit SELL order (requires --price)
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000.50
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
Order ID      : 123456789
Status        : FILLED
Executed Qty  : 0.001
Average Price : 96234.50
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
python main.py
```

- **Web UI URL**: [http://localhost:8000/](http://localhost:8000/)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Check Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)

### Open Web UI

Access [http://localhost:8000/](http://localhost:8000/) in your web browser. The form provides a clean column inputs structure. Toggling "Order Type" to `MARKET` will automatically disable the "Price" input field to prevent invalid LIMIT structures.

---

## Health Endpoint

Provides verification that the bot can connect to the Binance matching engines.

**Request:**
`GET /health`

**Successful Response:**
```json
{
  "status": "ok",
  "exchange": "Binance Futures Testnet"
}
```

---

## Logs

All validation requests, successful order executions, and failure reasons are logged directly to `backend/logs/trading.log`. It automatically rotates once file size reaches 10MB.

### Example Logs in `trading.log`

```text
2026-07-07 23:40:00 | INFO     | 
==================================================
ORDER REQUEST
==================================================
Symbol : BTCUSDT
Side : BUY
Type : MARKET
Quantity : 0.001
Price : -
==================================================
2026-07-07 23:40:01 | INFO     | 
==================================================
ORDER RESPONSE
==================================================
Order ID : 123456789
Status : FILLED
Executed Qty : 0.001
Average Price : 96234.50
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

## Future Improvements

- Add Stop-Loss / Take-Profit trigger configurations.
- Persist trades and execution histories using a database engine.
- Establish WebSocket connections for real-time market data streaming.
- Setup user-level authentication.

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
