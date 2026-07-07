"""
Application settings loaded from environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the backend/ directory
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=BACKEND_DIR / ".env")

BINANCE_API_KEY: str = os.getenv("BINANCE_API_KEY", "")
BINANCE_API_SECRET: str = os.getenv("BINANCE_API_SECRET", "")
BINANCE_USE_TESTNET: bool = os.getenv("BINANCE_USE_TESTNET", "True").lower() in ("true", "1", "yes")

# Futures Testnet base URL (used for reference / logging)
FUTURES_TESTNET_URL: str = "https://testnet.binancefuture.com"

# Server
PORT: int = int(os.getenv("PORT", "8000"))

# Logging
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
LOGS_DIR: Path = BACKEND_DIR / "logs"
LOG_FILE: str = "trading.log"
