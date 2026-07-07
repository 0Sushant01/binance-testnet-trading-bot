"""
FastAPI application entry point.

Starts the web server, registers API routes, and serves
the frontend static files.

Usage:
    cd backend
    python main.py
"""

import logging
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config.logging_config import setup_logging
from app.config.settings import PORT
from app.api.routes import router

# Initialize logging before anything else
setup_logging()
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(
    title="Binance Futures Trading Bot",
    description="REST API for placing orders on Binance Futures Testnet.",
    version="1.0.0",
)

# CORS — allow the frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(router)

# Serve frontend static files
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
    logger.info("Serving frontend from %s", FRONTEND_DIR)
else:
    logger.warning("Frontend directory not found at %s — serving API only.", FRONTEND_DIR)


@app.on_event("startup")
def on_startup():
    logger.info("Server started on port %s", PORT)
    logger.info("API docs: http://localhost:%s/docs", PORT)
    logger.info("Frontend:  http://localhost:%s/", PORT)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True,
    )
