"""Unit tests for data validation."""
import unittest
from decimal import Decimal
from datetime import datetime
from app.models import StockDataCreate, StockDataBase


class TestDataValidation(unittest.TestCase):
    """Test input validation for stock data."""
    
    def test_valid_stock_data(self):
        """Test creation of valid stock data."""
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            ticker="HINDALCO",
            open=Decimal("100.50"),
            high=Decimal("105.00"),
            low=Decimal("99.50"),
            close=Decimal("103.75"),
            volume=1000000,
        )
        self.assertEqual(data.ticker, "HINDALCO")
        self.assertEqual(data.volume, 1000000)
    
    def test_open_price_validation(self):
        """Test that open price must be positive."""
        with self.assertRaises(ValueError):
            StockDataCreate(
                datetime=datetime(2024, 1, 1, 10, 0, 0),
                open=Decimal("-100"),
                high=Decimal("105"),
                low=Decimal("99"),
                close=Decimal("103"),
                volume=1000000,
            )
    
    def test_high_price_must_be_highest(self):
        """Test that high price >= all other prices."""
        with self.assertRaises(ValueError):
            StockDataCreate(
                datetime=datetime(2024, 1, 1, 10, 0, 0),
                open=Decimal("100"),
                high=Decimal("95"),  # Less than open
                low=Decimal("99"),
                close=Decimal("103"),
                volume=1000000,
            )
    
    def test_low_price_must_be_lowest(self):
        """Test that low price <= all other prices."""
        with self.assertRaises(ValueError):
            StockDataCreate(
                datetime=datetime(2024, 1, 1, 10, 0, 0),
                open=Decimal("100"),
                high=Decimal("105"),
                low=Decimal("110"),  # Greater than high
                close=Decimal("103"),
                volume=1000000,
            )
    
    def test_volume_cannot_be_negative(self):
        """Test that volume must be non-negative."""
        with self.assertRaises(ValueError):
            StockDataCreate(
                datetime=datetime(2024, 1, 1, 10, 0, 0),
                open=Decimal("100"),
                high=Decimal("105"),
                low=Decimal("99"),
                close=Decimal("103"),
                volume=-1000,
            )
    
    def test_decimal_string_conversion(self):
        """Test that string prices are converted to Decimal."""
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            open="100.50",
            high="105.00",
            low="99.50",
            close="103.75",
            volume=1000000,
        )
        self.assertIsInstance(data.open, Decimal)
        self.assertIsInstance(data.high, Decimal)
    
    def test_float_to_decimal_conversion(self):
        """Test that float prices are converted to Decimal."""
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            open=100.50,
            high=105.00,
            low=99.50,
            close=103.75,
            volume=1000000,
        )
        self.assertIsInstance(data.open, Decimal)
    
    def test_default_ticker(self):
        """Test that ticker defaults to HINDALCO."""
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            open=Decimal("100"),
            high=Decimal("105"),
            low=Decimal("99"),
            close=Decimal("103"),
            volume=1000000,
        )
        self.assertEqual(data.ticker, "HINDALCO")
    
    def test_zero_volume(self):
        """Test that zero volume is allowed."""
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            open=Decimal("100"),
            high=Decimal("105"),
            low=Decimal("99"),
            close=Decimal("103"),
            volume=0,
        )
        self.assertEqual(data.volume, 0)
    
    def test_boundary_prices(self):
        """Test boundary conditions for prices."""
        # High equals all prices
        data = StockDataCreate(
            datetime=datetime(2024, 1, 1, 10, 0, 0),
            open=Decimal("100"),
            high=Decimal("100"),
            low=Decimal("100"),
            close=Decimal("100"),
            volume=1000000,
        )
        self.assertEqual(data.open, data.high)
        self.assertEqual(data.high, data.low)
        self.assertEqual(data.low, data.close)


class TestDataTypes(unittest.TestCase):
    """Test data type validation."""
    
    def test_datetime_required(self):
        """Test that datetime is required."""
        with self.assertRaises(Exception):
            StockDataCreate(
                open=Decimal("100"),
                high=Decimal("105"),
                low=Decimal("99"),
                close=Decimal("103"),
                volume=1000000,
            )
    
    def test_open_required(self):
        """Test that open price is required."""
        with self.assertRaises(Exception):
            StockDataCreate(
                datetime=datetime(2024, 1, 1, 10, 0, 0),
                high=Decimal("105"),
                low=Decimal("99"),
                close=Decimal("103"),
                volume=1000000,
            )
    
    def test_all_fields_required(self):
        """Test that all required fields are needed."""
        required_fields = ["datetime", "open", "high", "low", "close", "volume"]
        
        for field in required_fields:
            data_dict = {
                "datetime": datetime(2024, 1, 1, 10, 0, 0),
                "open": Decimal("100"),
                "high": Decimal("105"),
                "low": Decimal("99"),
                "close": Decimal("103"),
                "volume": 1000000,
            }
            del data_dict[field]
            
            with self.assertRaises(Exception):
                StockDataCreate(**data_dict)


if __name__ == "__main__":
    unittest.main()
