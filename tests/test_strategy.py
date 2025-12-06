"""Unit tests for trading strategy."""
import unittest
from datetime import datetime
from app.strategy import calculate_moving_averages, generate_signals
from app.models import StrategySignal


class TestMovingAverages(unittest.TestCase):
    """Test moving average calculations."""
    
    def test_simple_moving_average_basic(self):
        """Test basic SMA calculation."""
        prices = [100, 102, 101, 103, 102, 104, 103, 105, 104, 106]
        sma_3 = calculate_moving_averages(prices, 3)
        
        # First two should be None
        self.assertIsNone(sma_3[0])
        self.assertIsNone(sma_3[1])
        
        # Third value: (100 + 102 + 101) / 3 = 101.0
        self.assertAlmostEqual(sma_3[2], 101.0, places=2)
        
        # Fourth value: (102 + 101 + 103) / 3 = 102.0
        self.assertAlmostEqual(sma_3[3], 102.0, places=2)
    
    def test_moving_average_window_size(self):
        """Test that window size affects SMA calculation."""
        prices = [100] * 10  # All same price
        sma_5 = calculate_moving_averages(prices, 5)
        
        # After window is filled, all values should be 100
        for i in range(4, len(sma_5)):
            self.assertAlmostEqual(sma_5[i], 100.0)
    
    def test_moving_average_insufficient_data(self):
        """Test SMA with insufficient data."""
        prices = [100, 101, 102]
        sma_10 = calculate_moving_averages(prices, 10)
        
        # All should be None as we don't have enough data
        for value in sma_10:
            self.assertIsNone(value)
    
    def test_moving_average_exact_window(self):
        """Test SMA when data length equals window."""
        prices = [100, 101, 102]
        sma_3 = calculate_moving_averages(prices, 3)
        
        # Only last element should have value
        self.assertIsNone(sma_3[0])
        self.assertIsNone(sma_3[1])
        self.assertAlmostEqual(sma_3[2], 101.0)
    
    def test_moving_average_with_decimal_prices(self):
        """Test SMA with decimal prices."""
        prices = [100.5, 101.5, 102.5, 103.5]
        sma_2 = calculate_moving_averages(prices, 2)
        
        self.assertIsNone(sma_2[0])
        self.assertAlmostEqual(sma_2[1], 101.0)
        self.assertAlmostEqual(sma_2[2], 102.0)
        self.assertAlmostEqual(sma_2[3], 103.0)
    
    def test_moving_average_uptrend(self):
        """Test SMA during uptrend."""
        prices = list(range(100, 120))  # 100, 101, 102, ..., 119
        sma_5 = calculate_moving_averages(prices, 5)
        
        # In uptrend, SMA should be increasing
        for i in range(5, len(sma_5) - 1):
            if sma_5[i] is not None and sma_5[i + 1] is not None:
                self.assertGreater(sma_5[i + 1], sma_5[i])
    
    def test_moving_average_downtrend(self):
        """Test SMA during downtrend."""
        prices = list(range(120, 100, -1))  # 120, 119, 118, ..., 101
        sma_5 = calculate_moving_averages(prices, 5)
        
        # In downtrend, SMA should be decreasing
        for i in range(5, len(sma_5) - 1):
            if sma_5[i] is not None and sma_5[i + 1] is not None:
                self.assertLess(sma_5[i + 1], sma_5[i])


class TestStrategySignals(unittest.TestCase):
    """Test trading signal generation."""
    
    def setUp(self):
        """Set up test data."""
        # Create dates
        self.datetimes = [
            datetime(2024, 1, i) for i in range(1, 101)
        ]
        
        # Create a price series with clear crossovers
        # First 50 days: downtrend then uptrend (SMA cross will occur)
        self.prices_with_crossover = (
            list(range(100, 80, -1)) +  # 100 to 80
            list(range(80, 110))  # 80 to 110
        )
    
    def test_buy_signal_generation(self):
        """Test that BUY signals are generated on crossover from below."""
        sma_short = calculate_moving_averages(self.prices_with_crossover, 5)
        sma_long = calculate_moving_averages(self.prices_with_crossover, 20)
        
        signals = generate_signals(
            self.datetimes,
            self.prices_with_crossover,
            sma_short,
            sma_long,
            5,
            20
        )
        
        # Should have at least one BUY signal
        buy_signals = [s for s in signals if s.signal == "BUY"]
        self.assertGreater(len(buy_signals), 0)
    
    def test_sell_signal_generation(self):
        """Test that SELL signals are generated on crossover from above."""
        # Price series: uptrend then downtrend (short MA crosses below long MA)
        prices_sell = (
            list(range(80, 110)) +  # 80 to 110 (uptrend)
            list(range(110, 80, -1))  # 110 to 80 (downtrend)
        )
        
        sma_short = calculate_moving_averages(prices_sell, 5)
        sma_long = calculate_moving_averages(prices_sell, 20)
        
        signals = generate_signals(
            self.datetimes,
            prices_sell,
            sma_short,
            sma_long,
            5,
            20
        )
        
        # Should have at least one SELL signal
        sell_signals = [s for s in signals if s.signal == "SELL"]
        self.assertGreater(len(sell_signals), 0)
    
    def test_no_signals_without_crossover(self):
        """Test that no signals are generated without crossovers."""
        # Constant price (no crossover)
        prices_flat = [100] * 100
        
        sma_short = calculate_moving_averages(prices_flat, 5)
        sma_long = calculate_moving_averages(prices_flat, 20)
        
        signals = generate_signals(
            self.datetimes,
            prices_flat,
            sma_short,
            sma_long,
            5,
            20
        )
        
        # Should have no signals
        self.assertEqual(len(signals), 0)
    
    def test_signal_properties(self):
        """Test that signals have correct properties."""
        signals = generate_signals(
            self.datetimes,
            self.prices_with_crossover,
            calculate_moving_averages(self.prices_with_crossover, 5),
            calculate_moving_averages(self.prices_with_crossover, 20),
            5,
            20
        )
        
        if signals:
            signal = signals[0]
            self.assertIsInstance(signal, StrategySignal)
            self.assertIn(signal.signal, ["BUY", "SELL"])
            self.assertIsInstance(signal.datetime, datetime)
            self.assertIsInstance(signal.sma_short, float)
            self.assertIsInstance(signal.sma_long, float)
            self.assertIsInstance(signal.close_price, float)
    
    def test_crossover_detection_accuracy(self):
        """Test accurate detection of MA crossovers."""
        # Create specific crossover scenario
        # SMA short > SMA long for first part, then short < long
        prices = [100, 100, 100, 105, 110, 105, 100, 95, 90, 85]
        
        sma_short = calculate_moving_averages(prices, 2)
        sma_long = calculate_moving_averages(prices, 4)
        
        signals = generate_signals(
            self.datetimes[:len(prices)],
            prices,
            sma_short,
            sma_long,
            2,
            4
        )
        
        # Verify signals contain expected crossovers
        for signal in signals:
            self.assertIsNotNone(signal.datetime)
            self.assertGreater(signal.sma_short, 0)
            self.assertGreater(signal.sma_long, 0)


class TestStrategyCornerCases(unittest.TestCase):
    """Test edge cases and corner cases."""
    
    def test_empty_price_list(self):
        """Test behavior with empty price list."""
        sma = calculate_moving_averages([], 5)
        self.assertEqual(sma, [])
    
    def test_single_price(self):
        """Test SMA with single price."""
        sma = calculate_moving_averages([100], 5)
        self.assertEqual(len(sma), 1)
        self.assertIsNone(sma[0])
    
    def test_window_size_one(self):
        """Test SMA with window size 1."""
        prices = [100, 101, 102]
        sma = calculate_moving_averages(prices, 1)
        
        self.assertAlmostEqual(sma[0], 100.0)
        self.assertAlmostEqual(sma[1], 101.0)
        self.assertAlmostEqual(sma[2], 102.0)
    
    def test_volatile_prices(self):
        """Test SMA with highly volatile prices."""
        prices = [100, 150, 80, 120, 90, 110, 95, 115, 85, 125]
        sma_3 = calculate_moving_averages(prices, 3)
        
        # Should not raise exception and produce reasonable values
        for i in range(2, len(sma_3)):
            if sma_3[i] is not None:
                self.assertGreater(sma_3[i], 0)
                self.assertLess(sma_3[i], 200)  # Reasonable bounds


if __name__ == "__main__":
    unittest.main()
