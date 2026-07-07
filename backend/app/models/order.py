"""
Pydantic request model for order placement.

Used only by the FastAPI route for automatic JSON parsing.
The CLI and order_service do NOT depend on this model.
"""

from typing import Optional
from pydantic import BaseModel, Field


class OrderRequest(BaseModel):
    """Incoming order request payload."""

    symbol: str = Field(..., description="Trading pair symbol, e.g. BTCUSDT")
    side: str = Field(..., description="BUY or SELL")
    orderType: str = Field(..., description="MARKET or LIMIT")
    quantity: float = Field(..., description="Order quantity")
    price: Optional[float] = Field(None, description="Limit price (required for LIMIT orders)")
