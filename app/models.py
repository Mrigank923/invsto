"""Pydantic models for request/response validation."""
from pydantic import BaseModel, Field, validator
from decimal import Decimal
from datetime import datetime
from typing import Optional, List


class StockDataBase(BaseModel):
    """Base model for stock data."""
    datetime: datetime
    ticker: str = "HINDALCO"
    open: Decimal = Field(..., gt=0, description="Opening price")
    high: Decimal = Field(..., gt=0, description="High price")
    low: Decimal = Field(..., gt=0, description="Low price")
    close: Decimal = Field(..., gt=0, description="Closing price")
    volume: int = Field(..., ge=0, description="Trading volume")

    @validator("open", "high", "low", "close", pre=True)
    def convert_decimal(cls, v):
        """Convert to Decimal and validate."""
        if isinstance(v, str):
            v = Decimal(v)
        elif isinstance(v, (int, float)):
            v = Decimal(str(v))
        return v

    @validator("high")
    def validate_high(cls, v, values):
        """Ensure high >= open, close, low."""
        if "open" in values and v < values["open"]:
            raise ValueError("High price must be >= open price")
        if "close" in values and v < values["close"]:
            raise ValueError("High price must be >= close price")
        if "low" in values and v < values["low"]:
            raise ValueError("High price must be >= low price")
        return v

    @validator("low")
    def validate_low(cls, v, values):
        """Ensure low <= open, close, high."""
        if "open" in values and v > values["open"]:
            raise ValueError("Low price must be <= open price")
        if "close" in values and v > values["close"]:
            raise ValueError("Low price must be <= close price")
        return v


class StockDataCreate(StockDataBase):
    """Model for creating stock data."""
    pass


class StockDataResponse(StockDataBase):
    """Model for stock data response."""
    id: int
    createdAt: datetime
    updatedAt: datetime

    class Config:
        from_attributes = True


class StrategySignal(BaseModel):
    """Trading signal from strategy."""
    datetime: datetime
    signal: str  # "BUY", "SELL", or "HOLD"
    sma_short: float
    sma_long: float
    close_price: float


class StrategyPerformance(BaseModel):
    """Strategy performance metrics."""
    ticker: str
    start_date: datetime
    end_date: datetime
    total_records: int
    buy_signals: int
    sell_signals: int
    total_return: float
    win_rate: float
    signals: List[StrategySignal]
