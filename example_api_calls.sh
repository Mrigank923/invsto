#!/bin/bash
# Example API calls for the Invsto Trading Analysis System
# These examples can be run after starting the FastAPI server

echo "=== Invsto API Examples ==="
echo ""

# Health check
echo "1. Health Check"
echo "GET http://localhost:8000/health"
echo ""
curl -X GET "http://localhost:8000/health" | jq .
echo ""
echo "---"
echo ""

# Get all data with pagination
echo "2. Get All Stock Data (with limit and pagination)"
echo "GET http://localhost:8000/data?ticker=HINDALCO&limit=5&offset=0"
echo ""
curl -X GET "http://localhost:8000/data?ticker=HINDALCO&limit=5&offset=0" | jq .
echo ""
echo "---"
echo ""

# Get specific record by ID
echo "3. Get Specific Record by ID"
echo "GET http://localhost:8000/data/1"
echo ""
curl -X GET "http://localhost:8000/data/1" | jq .
echo ""
echo "---"
echo ""

# Add a new stock record
echo "4. Add New Stock Record (POST /data)"
echo "POST http://localhost:8000/data"
cat << 'EOF' | jq .
{
  "datetime": "2024-02-05T10:00:00",
  "ticker": "HINDALCO",
  "open": "440.00",
  "high": "445.00",
  "low": "438.00",
  "close": "442.50",
  "volume": 3000000
}
EOF
echo ""
# Uncomment to actually execute:
# curl -X POST "http://localhost:8000/data" \
#   -H "Content-Type: application/json" \
#   -d '{
#     "datetime": "2024-02-05T10:00:00",
#     "ticker": "HINDALCO",
#     "open": "440.00",
#     "high": "445.00",
#     "low": "438.00",
#     "close": "442.50",
#     "volume": 3000000
#   }' | jq .
echo ""
echo "---"
echo ""

# Add multiple records at once
echo "5. Add Multiple Records (POST /data/bulk)"
echo "POST http://localhost:8000/data/bulk"
cat << 'EOF' | jq .
[
  {
    "datetime": "2024-02-06T10:00:00",
    "ticker": "HINDALCO",
    "open": "442.50",
    "high": "448.00",
    "low": "440.75",
    "close": "445.25",
    "volume": 2900000
  },
  {
    "datetime": "2024-02-07T10:00:00",
    "ticker": "HINDALCO",
    "open": "445.50",
    "high": "450.00",
    "low": "443.75",
    "close": "447.50",
    "volume": 3100000
  }
]
EOF
echo ""
# Uncomment to actually execute:
# curl -X POST "http://localhost:8000/data/bulk" \
#   -H "Content-Type: application/json" \
#   -d '[
#     {
#       "datetime": "2024-02-06T10:00:00",
#       "ticker": "HINDALCO",
#       "open": "442.50",
#       "high": "448.00",
#       "low": "440.75",
#       "close": "445.25",
#       "volume": 2900000
#     },
#     {
#       "datetime": "2024-02-07T10:00:00",
#       "ticker": "HINDALCO",
#       "open": "445.50",
#       "high": "450.00",
#       "low": "443.75",
#       "close": "447.50",
#       "volume": 3100000
#     }
#   ]' | jq .
echo ""
echo "---"
echo ""

# Get strategy performance with default parameters
echo "6. Get Strategy Performance (Default: SMA(20/50))"
echo "GET http://localhost:8000/strategy/performance"
echo ""
curl -X GET "http://localhost:8000/strategy/performance" | jq .
echo ""
echo "---"
echo ""

# Get strategy performance with custom MA windows
echo "7. Get Strategy Performance (Custom: SMA(10/30))"
echo "GET http://localhost:8000/strategy/performance?short_window=10&long_window=30"
echo ""
curl -X GET "http://localhost:8000/strategy/performance?short_window=10&long_window=30" | jq .
echo ""
echo "---"
echo ""

# Delete a record
echo "8. Delete Record by ID"
echo "DELETE http://localhost:8000/data/1"
echo ""
# Uncomment to actually execute:
# curl -X DELETE "http://localhost:8000/data/1" | jq .
echo ""
echo "---"
echo ""

echo "=== Example cURL Commands ==="
echo ""
echo "# Get all data (first 10 records)"
echo 'curl -X GET "http://localhost:8000/data?limit=10" | jq .'
echo ""
echo "# Add a new record"
echo 'curl -X POST "http://localhost:8000/data" \\'
echo '  -H "Content-Type: application/json" \\'
echo '  -d '"'"'{...}'"'"
echo ""
echo "# Get strategy analysis"
echo 'curl -X GET "http://localhost:8000/strategy/performance?short_window=20&long_window=50" | jq .'
echo ""

echo ""
echo "=== Response Examples ==="
echo ""
echo "Single Stock Record Response:"
cat << 'EOF' | jq .
{
  "id": 1,
  "datetime": "2024-01-01T10:00:00",
  "ticker": "HINDALCO",
  "open": "398.50",
  "high": "405.75",
  "low": "397.25",
  "close": "403.00",
  "volume": 2500000,
  "createdAt": "2024-12-04T10:00:00Z",
  "updatedAt": "2024-12-04T10:00:00Z"
}
EOF
echo ""

echo "Strategy Performance Response:"
cat << 'EOF' | jq .
{
  "ticker": "HINDALCO",
  "start_date": "2024-01-01T10:00:00",
  "end_date": "2024-02-02T10:00:00",
  "total_records": 25,
  "buy_signals": 3,
  "sell_signals": 2,
  "total_return": 0.0245,
  "win_rate": 0.6666666666666666,
  "signals": [
    {
      "datetime": "2024-01-15T10:00:00",
      "signal": "BUY",
      "sma_short": 420.5,
      "sma_long": 410.25,
      "close_price": 422.0
    },
    {
      "datetime": "2024-01-25T10:00:00",
      "signal": "SELL",
      "sma_short": 435.0,
      "sma_long": 425.5,
      "close_price": 435.25
    }
  ]
}
EOF
echo ""

echo "Error Response (Validation Error):"
cat << 'EOF' | jq .
{
  "detail": [
    {
      "loc": ["body", "high"],
      "msg": "High price must be >= close price",
      "type": "value_error"
    }
  ]
}
EOF
echo ""

echo "=== Testing with httpx ==="
echo ""
echo "# Python example with httpx:"
cat << 'EOF'
import httpx

client = httpx.Client()

# Get all data
response = client.get("http://localhost:8000/data")
print(response.json())

# Add new record
data = {
    "datetime": "2024-02-05T10:00:00",
    "ticker": "HINDALCO",
    "open": "440.00",
    "high": "445.00",
    "low": "438.00",
    "close": "442.50",
    "volume": 3000000
}
response = client.post("http://localhost:8000/data", json=data)
print(response.json())

# Get strategy performance
response = client.get("http://localhost:8000/strategy/performance")
performance = response.json()
print(f"Total return: {performance['total_return']:.2%}")
print(f"Win rate: {performance['win_rate']:.2%}")
print(f"Buy signals: {performance['buy_signals']}")
print(f"Sell signals: {performance['sell_signals']}")
EOF
echo ""

echo "=== Using Swagger UI ==="
echo ""
echo "Access interactive API documentation:"
echo "- Swagger UI: http://localhost:8000/docs"
echo "- ReDoc: http://localhost:8000/redoc"
echo ""
echo "You can test all endpoints directly in the browser!"
echo ""

echo "=== Running Tests ==="
echo ""
echo "# Run all tests"
echo "pytest tests/ -v"
echo ""
echo "# Run with coverage"
echo "pytest tests/ --cov=app --cov-report=html"
echo ""
echo "# Run specific test file"
echo "pytest tests/test_strategy.py -v"
echo ""

echo "Done!"
