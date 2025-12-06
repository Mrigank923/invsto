# Quick Start Guide

## Option 1: Docker Compose (Recommended - Easiest)

### Prerequisites
- Docker
- Docker Compose

### Steps

1. **Navigate to project directory:**
   ```bash
   cd /home/zoro/cursor-projects/invsto
   ```

2. **Start services:**
   ```bash
   docker-compose up -d
   ```

   This will:
   - Build FastAPI image
   - Create PostgreSQL container
   - Start both services
   - Create database and tables

3. **Wait for services to be healthy (30-60 seconds):**
   ```bash
   docker-compose ps
   ```

   All should show "healthy" status.

4. **Seed database with sample data:**
   ```bash
   docker-compose exec fastapi python seed_data.py
   ```

5. **Access the API:**
   - **Interactive Docs**: http://localhost:8000/docs
   - **Alternative Docs**: http://localhost:8000/redoc
   - **Health Check**: http://localhost:8000/health

### Test the API

**Get all data:**
```bash
curl http://localhost:8000/data
```

**Add new record:**
```bash
curl -X POST http://localhost:8000/data \
  -H "Content-Type: application/json" \
  -d '{
    "datetime": "2024-02-05T10:00:00",
    "ticker": "HINDALCO",
    "open": "440.00",
    "high": "445.00",
    "low": "438.00",
    "close": "442.50",
    "volume": 3000000
  }'
```

**Get strategy performance:**
```bash
curl http://localhost:8000/strategy/performance
```

**Run tests:**
```bash
docker-compose exec fastapi pytest tests/ -v
```

**Check test coverage:**
```bash
docker-compose exec fastapi pytest tests/ --cov=app --cov-report=term-missing
```

### Stop services:
```bash
docker-compose down
```

To remove volumes (clears database):
```bash
docker-compose down -v
```

---

## Option 2: Local Development

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Node.js 18+ (for Prisma)

### Steps

1. **Clone and navigate:**
   ```bash
   cd /home/zoro/cursor-projects/invsto
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   npm install
   ```

4. **Configure database:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   ```env
   DATABASE_URL="postgresql://user:password@localhost:5432/invsto"
   ```

5. **Run Prisma migrations:**
   ```bash
   npx prisma migrate dev --name init
   ```

6. **Seed database:**
   ```bash
   python seed_data.py
   ```

7. **Start FastAPI server:**
   ```bash
   uvicorn app:app --reload
   ```

   Server will start at http://localhost:8000

### Test the API

Same curl commands as Docker option above.

### Run tests:
```bash
pytest tests/ -v
```

### Check coverage:
```bash
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html
```

---

## API Endpoints Summary

### Data Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/data` | Get all records (paginated) |
| GET | `/data/{id}` | Get specific record |
| POST | `/data` | Add single record |
| POST | `/data/bulk` | Add multiple records |
| DELETE | `/data/{id}` | Delete record |

### Strategy Analysis

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/strategy/performance` | Get MA crossover analysis |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |

---

## Common Tasks

### Add sample data
```bash
# Docker
docker-compose exec fastapi python seed_data.py

# Local
python seed_data.py
```

### View database directly
```bash
# Docker
docker-compose exec postgres psql -U user -d invsto

# Local
psql postgresql://user:password@localhost:5432/invsto
```

### View API docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Run specific test
```bash
# Docker
docker-compose exec fastapi pytest tests/test_strategy.py::TestMovingAverages -v

# Local
pytest tests/test_strategy.py::TestMovingAverages -v
```

---

## Troubleshooting

### Port already in use
```bash
# Find process using port 8000
lsof -i :8000

# Kill process if needed
kill -9 <PID>
```

### Database connection error
```bash
# Check PostgreSQL is running
docker-compose logs postgres

# Verify DATABASE_URL in .env
cat .env | grep DATABASE_URL
```

### Test failures
```bash
# Run with verbose output
pytest tests/ -vv

# Run single test
pytest tests/test_data_validation.py::TestDataValidation::test_valid_stock_data -v
```

### Clear database and start fresh
```bash
# Docker
docker-compose down -v
docker-compose up -d
docker-compose exec fastapi python seed_data.py

# Local
dropdb invsto
createdb invsto
npx prisma migrate dev --name init
python seed_data.py
```

---

## Next Steps

1. **Explore API**: Visit http://localhost:8000/docs
2. **Add more data**: Use POST /data endpoint
3. **Analyze strategy**: Check GET /strategy/performance
4. **Run tests**: Execute `pytest tests/`
5. **Review code**: Check `app/` directory structure

For detailed documentation, see `README.md`
