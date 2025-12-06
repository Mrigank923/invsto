"""Strategy endpoints for trading strategy analysis."""
from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
import logging
from decimal import Decimal

from app.database import get_db
from app.models import StrategyPerformance, StrategySignal
from app.strategy import calculate_moving_averages, generate_signals

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/performance", response_model=StrategyPerformance)
async def get_strategy_performance(
    ticker: str = Query("HINDALCO"),
    short_window: int = Query(20, ge=2, le=200),
    long_window: int = Query(50, ge=2, le=500),
):
    """
    Calculate and return the performance of moving average crossover strategy.
    
    - **ticker**: Stock ticker symbol
    - **short_window**: Short-term moving average window (default: 20 days)
    - **long_window**: Long-term moving average window (default: 50 days)
    
    Returns:
    - Strategy signals (BUY, SELL, HOLD)
    - Performance metrics (win rate, total return)
    """
    try:
        db = get_db()
        
        # Fetch all records for the ticker
        records = await db.stockdata.find_many(
            where={"ticker": ticker},
            order_by={"datetime": "asc"},
        )
        
        if len(records) < long_window:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient data. Need at least {long_window} records, got {len(records)}"
            )
        
        logger.info(f"Analyzing {len(records)} records for {ticker}")
        
        # Extract data
        close_prices = [float(record["close"]) for record in records]
        datetimes = [record["datetime"] for record in records]
        
        # Calculate moving averages
        sma_short = calculate_moving_averages(close_prices, short_window)
        sma_long = calculate_moving_averages(close_prices, long_window)
        
        # Generate signals
        signals = generate_signals(
            datetimes, close_prices, sma_short, sma_long,
            short_window, long_window
        )
        
        # Calculate performance metrics
        buy_count = sum(1 for s in signals if s.signal == "BUY")
        sell_count = sum(1 for s in signals if s.signal == "SELL")
        
        # Calculate returns (simple strategy: buy on BUY signal, sell on SELL signal)
        returns = []
        entry_price = None
        for signal in signals:
            if signal.signal == "BUY" and entry_price is None:
                entry_price = signal.close_price
            elif signal.signal == "SELL" and entry_price is not None:
                returns.append((signal.close_price - entry_price) / entry_price)
                entry_price = None
        
        total_return = sum(returns) if returns else 0.0
        win_rate = len([r for r in returns if r > 0]) / len(returns) if returns else 0.0
        
        performance = StrategyPerformance(
            ticker=ticker,
            start_date=datetimes[0],
            end_date=datetimes[-1],
            total_records=len(records),
            buy_signals=buy_count,
            sell_signals=sell_count,
            total_return=total_return,
            win_rate=win_rate,
            signals=signals,
        )
        
        logger.info(
            f"Strategy performance: {buy_count} buys, {sell_count} sells, "
            f"return: {total_return:.2%}, win_rate: {win_rate:.2%}"
        )
        
        return performance
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating strategy performance: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error calculating strategy: {str(e)}"
        )
