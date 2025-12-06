# Architecture & Design Documentation

## System Overview

The Invsto system is a full-stack trading analysis platform that combines:
- **FastAPI**: High-performance REST API framework
- **PostgreSQL**: Robust relational database
- **Prisma ORM**: Type-safe database access
- **Docker**: Container orchestration
- **Python**: Core strategy engine

```
┌─────────────────────────────────────────────────┐
│         Client (Browser/API Client)              │
└───────────────────┬─────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────┐
│           FastAPI Application                    │
│  ┌──────────────────────────────────────────┐  │
│  │  Routes (data.py, strategy.py)           │  │
│  │  ├─ GET  /data                           │  │
│  │  ├─ POST /data                           │  │
│  │  ├─ POST /data/bulk                      │  │
│  │  ├─ DELETE /data/{id}                    │  │
│  │  └─ GET /strategy/performance            │  │
│  └──────────────────────────────────────────┘  │
│           ▲                                      │
│           │                                      │
│  ┌────────┴────────────────────────────────┐   │
│  │  Pydantic Models (models.py)            │   │
│  │  ├─ StockDataBase                       │   │
│  │  ├─ StockDataCreate                     │   │
│  │  ├─ StockDataResponse                   │   │
│  │  ├─ StrategySignal                      │   │
│  │  └─ StrategyPerformance                 │   │
│  └────────────────────────────────────────┘   │
│           ▲                                      │
│           │                                      │
│  ┌────────┴────────────────────────────────┐   │
│  │  Business Logic (strategy.py)           │   │
│  │  ├─ calculate_moving_averages()         │   │
│  │  └─ generate_signals()                  │   │
│  └────────┬────────────────────────────────┘   │
│           │                                      │
└───────────┼──────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────┐
│        Prisma Client (ORM)                       │
│  - Type-safe queries                            │
│  - Automatic migrations                         │
│  - Connection pooling                           │
└────────────────┬────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────┐
│      PostgreSQL Database                         │
│  ┌──────────────────────────────────────────┐  │
│  │  StockData Table                         │  │
│  │  ├─ id (PK)                              │  │
│  │  ├─ datetime (UNIQUE, indexed)           │  │
│  │  ├─ ticker (indexed)                     │  │
│  │  ├─ open, high, low, close (DECIMAL)    │  │
│  │  ├─ volume (BIGINT)                      │  │
│  │  └─ timestamps (createdAt, updatedAt)    │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
```

## Component Architecture

### 1. API Layer (`app/routes/`)

#### data.py
Handles all data CRUD operations:
- **GET /data**: Fetch records with pagination
- **GET /data/{id}**: Fetch single record
- **POST /data**: Create single record with validation
- **POST /data/bulk**: Create multiple records atomically
- **DELETE /data/{id}**: Remove record

Key features:
- Pydantic validation on input
- Error handling and logging
- Pagination support
- Duplicate detection

#### strategy.py
Handles trading strategy analysis:
- **GET /strategy/performance**: Calculate MA crossover metrics
- Queries historical data
- Generates buy/sell signals
- Calculates performance metrics

### 2. Data Validation Layer (`app/models.py`)

**Pydantic Models:**
- `StockDataBase`: Base schema with validation rules
- `StockDataCreate`: For POST requests
- `StockDataResponse`: For API responses
- `StrategySignal`: Individual trading signal
- `StrategyPerformance`: Aggregated performance metrics

**Validation Rules:**
```
├─ Price Validation
│  ├─ All prices must be positive (> 0)
│  ├─ high >= max(open, close, low)
│  ├─ low <= min(open, close, high)
│  └─ Automatic Decimal conversion
│
├─ Volume Validation
│  └─ Must be non-negative (>= 0)
│
└─ Data Type Validation
   ├─ datetime: ISO format timestamp
   ├─ ticker: String (default: HINDALCO)
   └─ All fields required except ticker
```

### 3. Business Logic Layer (`app/strategy.py`)

#### Moving Average Calculation
```python
def calculate_moving_averages(prices, window):
    """
    Simple Moving Average (SMA) calculation
    
    Algorithm:
    1. For each position i >= window-1:
       SMA[i] = sum(prices[i-window+1:i+1]) / window
    2. Return array with NaN for early positions
    
    Time Complexity: O(n*window)
    Space Complexity: O(n)
    """
```

#### Signal Generation
```
Crossover Detection:
1. For each position where both MAs are available:
2. Check previous and current MA relationship:
   
   BUY Signal:
   └─ prev_short <= prev_long AND current_short > current_long
      (MA crosses from below = bullish)
   
   SELL Signal:
   └─ prev_short >= prev_long AND current_short < current_long
      (MA crosses from above = bearish)
   
   HOLD:
   └─ No crossover detected
```

### 4. Database Layer (`app/database.py`)

**Global Prisma Client:**
```python
db: Prisma = None  # Global instance

async def init_db():
    """Initialize connection on startup"""
    
async def close_db():
    """Close connection on shutdown"""
    
def get_db() -> Prisma:
    """Get current client instance"""
```

**Connection Lifecycle:**
```
1. Application startup → init_db()
   ├─ Create Prisma instance
   └─ Connect to PostgreSQL
   
2. Request handling
   ├─ get_db() returns instance
   └─ Queries execute
   
3. Application shutdown → close_db()
   └─ Disconnect from database
```

### 5. Database Schema (`prisma/schema.prisma`)

```prisma
model StockData {
  id        Int     @id @default(autoincrement())
  datetime  DateTime @unique         // Unique trading timestamp
  ticker    String  @default("HINDALCO")
  open      Decimal @db.Decimal(10, 2)
  high      Decimal @db.Decimal(10, 2)
  low       Decimal @db.Decimal(10, 2)
  close     Decimal @db.Decimal(10, 2)
  volume    BigInt
  createdAt DateTime @default(now())
  updatedAt DateTime @updatedAt

  @@index([datetime])    // Optimize temporal queries
  @@index([ticker])      // Optimize ticker filtering
}
```

## Data Flow Examples

### Example 1: Adding Stock Data

```
User Request (POST /data)
    ↓
FastAPI Receives JSON
    ↓
Pydantic Validation
├─ Parse types
├─ Validate ranges
├─ Check logical constraints (high >= others)
└─ Reject if invalid → 422 Unprocessable Entity
    ↓
Route Handler (data.py)
├─ Check for duplicates
└─ Reject if exists → 409 Conflict
    ↓
Prisma Client
├─ Convert Decimal → string
└─ Execute: INSERT INTO StockData
    ↓
Database
├─ Store record
└─ Return created record
    ↓
Response to User
└─ 200 with StockDataResponse model
```

### Example 2: Strategy Analysis

```
User Request (GET /strategy/performance)
    ↓
Route Handler (strategy.py)
├─ Query parameters: ticker, short_window, long_window
└─ Validate parameters
    ↓
Prisma Client
├─ Query: SELECT * FROM StockData WHERE ticker = ?
├─ Order by datetime ASC
└─ Return all records
    ↓
Business Logic (strategy.py)
├─ calculate_moving_averages(prices, short_window)
├─ calculate_moving_averages(prices, long_window)
└─ generate_signals(datetimes, prices, sma_short, sma_long)
    ↓
Signal Processing
├─ Detect crossovers
├─ Generate BUY/SELL signals
└─ Calculate performance metrics
    ↓
Response
└─ StrategyPerformance model with signals array
```

## Testing Architecture

### Unit Tests (`tests/`)

```
tests/
├─ test_data_validation.py
│  ├─ TestDataValidation (10 tests)
│  │  ├─ Valid data creation
│  │  ├─ Price validation (high, low, open, close)
│  │  ├─ Volume validation
│  │  ├─ Decimal conversion
│  │  └─ Boundary conditions
│  └─ TestDataTypes (3 tests)
│     └─ Required field validation
│
└─ test_strategy.py
   ├─ TestMovingAverages (7 tests)
   │  ├─ Basic SMA calculation
   │  ├─ Window size effects
   │  ├─ Insufficient data
   │  ├─ Uptrend/downtrend patterns
   │  └─ Decimal prices
   │
   ├─ TestStrategySignals (5 tests)
   │  ├─ BUY signal generation
   │  ├─ SELL signal generation
   │  ├─ No signals without crossover
   │  ├─ Signal properties
   │  └─ Crossover accuracy
   │
   └─ TestStrategyCornerCases (5 tests)
      ├─ Empty data
      ├─ Single price
      ├─ Window size 1
      ├─ Volatile prices
      └─ Edge case handling
```

**Total: 30+ unit tests covering >80% of code**

## Docker Architecture

```
docker-compose.yml
├─ postgres service
│  ├─ Image: postgres:15-alpine
│  ├─ Ports: 5432:5432
│  ├─ Volume: postgres_data
│  ├─ Health check: pg_isready
│  └─ Environment: credentials
│
└─ fastapi service
   ├─ Build: ./Dockerfile
   ├─ Ports: 8000:8000
   ├─ Depends on: postgres (healthy)
   ├─ Volumes: ./app:/app/app (development)
   ├─ Health check: curl /health
   └─ Restart policy: unless-stopped
```

## Request Lifecycle

```
1. HTTP Request arrives at port 8000
   │
   ├─ CORS Middleware checks origin
   │
   ├─ Router matches endpoint
   │
   ├─ Path parameters parsed
   │
   ├─ Query parameters validated
   │
   ├─ Request body deserialized
   │
   ├─ Pydantic model validates
   │
   ├─ Route handler executes
   │
   ├─ Database query executes
   │
   ├─ Response model created
   │
   ├─ JSON serialization
   │
   └─ HTTP Response returned (200/400/404/500)
```

## Error Handling Strategy

```
Error Categories:
│
├─ 400 Bad Request
│  └─ Invalid input format or logic violation
│
├─ 404 Not Found
│  └─ Resource doesn't exist
│
├─ 409 Conflict
│  └─ Duplicate datetime or other conflict
│
└─ 500 Server Error
   └─ Unexpected server condition

All errors return:
{
  "detail": "Descriptive error message"
}
```

## Performance Considerations

### Database Optimization
- **Indexes**: datetime and ticker are indexed for O(log n) lookups
- **Pagination**: Limit/offset prevents loading entire dataset
- **Connection pooling**: Prisma manages connection pool
- **Decimal precision**: DECIMAL(10,2) ensures accuracy

### API Optimization
- **Lazy loading**: Data only queried when needed
- **Validation early**: Pydantic validates before DB query
- **Async operations**: Prisma supports async/await
- **Minimal serialization**: Only necessary fields in response

### Scaling Strategies
1. **Horizontal**: Multiple FastAPI containers behind load balancer
2. **Vertical**: Increase PostgreSQL resources
3. **Caching**: Add Redis for frequently accessed data
4. **Read replicas**: PostgreSQL replication for read-heavy workloads
5. **Partitioning**: Shard data by ticker or date range

## Security Considerations

- **Input validation**: Pydantic ensures type safety
- **SQL injection prevention**: Prisma uses parameterized queries
- **CORS enabled**: Configurable origin restrictions
- **Error messages**: No sensitive information leakage
- **Type checking**: Static type hints catch errors
- **Logging**: Audit trail for debugging

## Future Enhancements

1. **Authentication**: JWT tokens for API access
2. **Advanced strategies**: MACD, RSI, Bollinger Bands
3. **Real-time data**: WebSocket support
4. **Backtesting**: Historical strategy simulation
5. **Alerts**: Email/SMS notifications on signals
6. **Multi-ticker support**: Compare multiple stocks
7. **Custom indicators**: User-defined strategy parameters
8. **Database sharding**: Scale to billions of records
