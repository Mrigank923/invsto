# Invsto - Stock Trading Analysis System

A comprehensive stock trading analysis system built with FastAPI, PostgreSQL, Prisma, and Python.

## Features

- **FastAPI REST API** with input validation using Pydantic models
- **PostgreSQL database** with Prisma ORM for type-safe database operations
- **Moving Average Crossover Strategy** for automated trading signal generation
- **Docker containerization** for easy deployment
- **Comprehensive unit tests** with >80% code coverage
- **Production-ready** error handling and logging

## Architecture

```
invsto/
├── app/
│   ├── __init__.py          # FastAPI app initialization
│   ├── database.py          # Database connection management
│   ├── models.py            # Pydantic validation models
│   ├── strategy.py          # Trading strategy logic
│   └── routes/
│       ├── data.py          # Data CRUD endpoints
│       └── strategy.py      # Strategy analysis endpoints
├── prisma/
│   └── schema.prisma        # Database schema
├── tests/
│   ├── test_data_validation.py   # Input validation tests
│   └── test_strategy.py          # Strategy logic tests
├── sample_data.py           # Sample HINDALCO data
├── seed_data.py             # Database seeding script
├── requirements.txt         # Python dependencies
├── Dockerfile               # Docker image definition
└── docker-compose.yml       # Multi-container orchestration
```

## Setup & Installation

### Prerequisites

- Docker & Docker Compose (recommended)
- Python 3.11+
- PostgreSQL 15+ (if running locally)
- Node.js 18+ (for Prisma CLI)

### Quick Start with Docker

1. **Clone and navigate to project:**
   ```bash
   cd /home/zoro/cursor-projects/invsto
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Start services:**
   ```bash
   docker-compose up -d
   ```

4. **Verify services are running:**
   ```bash
   docker-compose ps
   ```

5. **Seed database with sample data:**
   ```bash
   docker-compose exec fastapi python seed_data.py
   ```

6. **Access API:**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Local Development Setup

1. **Install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

3. **Install Prisma CLI:**
   ```bash
   npm install
   npx prisma migrate dev --name init
   ```

4. **Seed database:**
   ```bash
   python seed_data.py
   ```

5. **Run application:**
   ```bash
   uvicorn app:app --reload
   ```

## API Documentation

### Data Endpoints

#### GET /data
Fetch all stock records with pagination.

**Query Parameters:**
- `ticker` (string, default: "HINDALCO"): Stock symbol
- `limit` (integer, 1-1000, default: 100): Records to return
- `offset` (integer, default: 0): Records to skip

**Example:**
```bash
curl "http://localhost:8000/data?ticker=HINDALCO&limit=50"
```

**Response:**
```json
[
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
]
```

#### GET /data/{record_id}
Fetch a specific stock record by ID.

**Example:**
```bash
curl "http://localhost:8000/data/1"
```

#### POST /data
Add a new stock record with validation.

**Request Body:**
```json
{
  "datetime": "2024-02-03T10:00:00",
  "ticker": "HINDALCO",
  "open": "435.50",
  "high": "440.00",
  "low": "433.75",
  "close": "438.25",
  "volume": 2900000
}
```

**Validation Rules:**
- All prices must be positive
- High ≥ max(open, close, low)
- Low ≤ min(open, close, high)
- Volume must be non-negative
- Datetime must be unique

**Example:**
```bash
curl -X POST "http://localhost:8000/data" \
  -H "Content-Type: application/json" \
  -d '{
    "datetime": "2024-02-03T10:00:00",
    "ticker": "HINDALCO",
    "open": "435.50",
    "high": "440.00",
    "low": "433.75",
    "close": "438.25",
    "volume": 2900000
  }'
```

#### POST /data/bulk
Add multiple stock records in bulk.

**Request Body:**
```json
[
  {
    "datetime": "2024-02-03T10:00:00",
    "ticker": "HINDALCO",
    "open": "435.50",
    "high": "440.00",
    "low": "433.75",
    "close": "438.25",
    "volume": 2900000
  },
  {
    "datetime": "2024-02-04T10:00:00",
    "ticker": "HINDALCO",
    "open": "438.50",
    "high": "442.00",
    "low": "436.75",
    "close": "440.25",
    "volume": 2800000
  }
]
```

#### DELETE /data/{record_id}
Delete a specific stock record.

**Example:**
```bash
curl -X DELETE "http://localhost:8000/data/1"
```

### Strategy Endpoints

#### GET /strategy/performance
Calculate and return moving average crossover strategy performance.

**Query Parameters:**
- `ticker` (string, default: "HINDALCO"): Stock symbol
- `short_window` (integer, 2-200, default: 20): Short-term MA window
- `long_window` (integer, 2-500, default: 50): Long-term MA window

**Example:**
```bash
curl "http://localhost:8000/strategy/performance?ticker=HINDALCO&short_window=20&long_window=50"
```

**Response:**
```json
{
  "ticker": "HINDALCO",
  "start_date": "2024-01-01T10:00:00",
  "end_date": "2024-02-02T10:00:00",
  "total_records": 25,
  "buy_signals": 3,
  "sell_signals": 2,
  "total_return": 0.0245,
  "win_rate": 0.667,
  "signals": [
    {
      "datetime": "2024-01-15T10:00:00",
      "signal": "BUY",
      "sma_short": 420.50,
      "sma_long": 410.25,
      "close_price": 422.00
    },
    {
      "datetime": "2024-01-25T10:00:00",
      "signal": "SELL",
      "sma_short": 435.00,
      "sma_long": 425.50,
      "close_price": 435.25
    }
  ]
}
```

## Moving Average Crossover Strategy

### Algorithm

The strategy generates trading signals based on the crossover of two exponential moving averages:

1. **Short-term MA** (default: 20 periods): Faster, more responsive to price changes
2. **Long-term MA** (default: 50 periods): Slower, indicates overall trend

### Signal Generation

- **BUY Signal**: When short MA crosses above long MA (bullish crossover)
- **SELL Signal**: When short MA crosses below long MA (bearish crossover)
- **HOLD**: When no crossover occurs

### Performance Metrics

- **Total Return**: Sum of returns from all closed trades
- **Win Rate**: Percentage of profitable trades
- **Buy Signals**: Count of generated buy signals
- **Sell Signals**: Count of generated sell signals

## Testing

### Run All Tests

```bash
# With coverage report
pytest tests/ --cov=app --cov-report=html

# Quick test run
pytest tests/

# Verbose output
pytest tests/ -v
```

### Test Coverage

Current test coverage: **>80%**

**Test Suites:**

1. **Data Validation Tests** (`tests/test_data_validation.py`)
   - Valid stock data creation
   - Price validation (open, high, low, close)
   - Volume validation
   - Decimal conversion
   - Boundary conditions
   - Data type validation

2. **Strategy Tests** (`tests/test_strategy.py`)
   - Moving average calculations
   - BUY/SELL signal generation
   - Crossover detection
   - Edge cases (empty data, single price, volatile prices)
   - Corner cases

### Generate Coverage Report

```bash
pytest tests/ --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

## Database Schema

### StockData Table

```sql
CREATE TABLE StockData (
  id INTEGER PRIMARY KEY AUTO_INCREMENT,
  datetime TIMESTAMP UNIQUE NOT NULL,
  ticker VARCHAR(10) DEFAULT 'HINDALCO',
  open DECIMAL(10, 2) NOT NULL,
  high DECIMAL(10, 2) NOT NULL,
  low DECIMAL(10, 2) NOT NULL,
  close DECIMAL(10, 2) NOT NULL,
  volume BIGINT NOT NULL,
  createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX (datetime),
  INDEX (ticker)
);
```

## Deployment

### Using Docker Compose (Production)

1. **Build images:**
   ```bash
   docker-compose build
   ```

2. **Start services:**
   ```bash
   docker-compose up -d
   ```

3. **View logs:**
   ```bash
   docker-compose logs -f fastapi
   ```

4. **Stop services:**
   ```bash
   docker-compose down
   ```

### Environment Variables

Create `.env` file:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/invsto
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=invsto
```

## Error Handling

### Common Errors

**400 Bad Request**
- Invalid input data format
- Price validation failure
- Insufficient records for strategy

**404 Not Found**
- Record ID doesn't exist

**409 Conflict**
- Duplicate datetime entry

**500 Internal Server Error**
- Database connection issues
- Unexpected server errors

All errors include descriptive messages in JSON format.

## Performance Optimization

- **Indexed Queries**: datetime and ticker fields are indexed for fast lookups
- **Pagination**: Limit results to prevent large dataset transfers
- **Decimal Precision**: Using DECIMAL(10,2) for accurate price storage
- **Connection Pooling**: Managed by Prisma client

## Development Workflow

```bash
# 1. Make code changes
# 2. Run tests
pytest tests/ -v

# 3. Check coverage
pytest tests/ --cov=app --cov-report=term-missing

# 4. Format code (optional)
black app/ tests/

# 5. Lint code (optional)
flake8 app/ tests/

# 6. Commit and push
git add .
git commit -m "feat: describe changes"
```

## Troubleshooting

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker-compose ps

# View database logs
docker-compose logs postgres

# Reset database
docker-compose exec postgres psql -U user -d invsto -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
```

### API Not Responding

```bash
# Check FastAPI logs
docker-compose logs fastapi

# Verify health endpoint
curl http://localhost:8000/health

# Check port availability
netstat -tln | grep 8000
```

### Seed Data Failed

```bash
# Run seed script with verbose output
docker-compose exec fastapi python -v seed_data.py

# Check existing data
docker-compose exec fastapi python -c "from app.database import *; import asyncio; print(asyncio.run(get_db().stockdata.count()))"
```

## References

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Prisma ORM](https://www.prisma.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Python Testing Best Practices](https://realpython.com/python-testing/)
- [Docker Documentation](https://docs.docker.com/)

## License

ISC

## Support

For issues and questions, please refer to the documentation above or check the logs for detailed error information.
