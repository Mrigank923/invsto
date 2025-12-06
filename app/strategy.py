"""Trading strategy implementation - Moving Average Crossover."""
from typing import List
from datetime import datetime
from app.models import StrategySignal


def calculate_moving_averages(prices: List[float], window: int) -> List[float]:
    """
    Calculate Simple Moving Average (SMA).
    
    Args:
        prices: List of price values
        window: Window size for moving average
        
    Returns:
        List of moving averages (NaN values for early periods)
    """
    if len(prices) < window:
        return [None] * len(prices)
    
    moving_averages = [None] * len(prices)
    
    for i in range(window - 1, len(prices)):
        window_prices = prices[i - window + 1:i + 1]
        sma = sum(window_prices) / window
        moving_averages[i] = sma
    
    return moving_averages


def generate_signals(
    datetimes: List[datetime],
    close_prices: List[float],
    sma_short: List[float],
    sma_long: List[float],
    short_window: int,
    long_window: int,
) -> List[StrategySignal]:
    """
    Generate buy/sell signals based on moving average crossover.
    
    Rules:
    - BUY signal: Short MA crosses above Long MA
    - SELL signal: Short MA crosses below Long MA
    - HOLD: No crossover
    
    Args:
        datetimes: List of datetime values
        close_prices: List of closing prices
        sma_short: List of short-term moving averages
        sma_long: List of long-term moving averages
        short_window: Short window size
        long_window: Long window size
        
    Returns:
        List of trading signals
    """
    signals = []
    previous_signal = None
    
    # Start from long_window index where both MAs are available
    for i in range(long_window, len(close_prices)):
        if sma_short[i] is None or sma_long[i] is None:
            continue
        
        current_short = sma_short[i]
        current_long = sma_long[i]
        prev_short = sma_short[i - 1]
        prev_long = sma_long[i - 1]
        
        # Skip if previous values are None
        if prev_short is None or prev_long is None:
            continue
        
        # Determine signal based on crossover
        signal_type = "HOLD"
        
        # Check for crossover
        if prev_short <= prev_long and current_short > current_long:
            # Crossover from below (BUY signal)
            signal_type = "BUY"
        elif prev_short >= prev_long and current_short < current_long:
            # Crossover from above (SELL signal)
            signal_type = "SELL"
        
        # Only include BUY/SELL signals, filter out HOLD
        if signal_type in ["BUY", "SELL"]:
            signal = StrategySignal(
                datetime=datetimes[i],
                signal=signal_type,
                sma_short=current_short,
                sma_long=current_long,
                close_price=close_prices[i],
            )
            signals.append(signal)
    
    return signals
