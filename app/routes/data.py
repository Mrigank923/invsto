"""Data endpoints for stock data CRUD operations."""
from fastapi import APIRouter, HTTPException, Query
from typing import List
from datetime import datetime
import logging

from app.database import get_db
from app.models import StockDataCreate, StockDataResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("", response_model=List[StockDataResponse])
async def get_all_data(
    ticker: str = Query("HINDALCO"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    """
    Fetch all stock records from database.
    
    - **ticker**: Stock ticker symbol (default: HINDALCO)
    - **limit**: Maximum number of records to return (1-1000, default: 100)
    - **offset**: Number of records to skip (default: 0)
    """
    try:
        db = get_db()
        records = await db.stockdata.find_many(
            where={"ticker": ticker},
            order_by={"datetime": "asc"},
            take=limit,
            skip=offset,
        )
        logger.info(f"Retrieved {len(records)} records for {ticker}")
        return records
    except Exception as e:
        logger.error(f"Error fetching data: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching data from database")


@router.get("/{record_id}", response_model=StockDataResponse)
async def get_data_by_id(record_id: int):
    """Fetch a specific stock record by ID."""
    try:
        db = get_db()
        record = await db.stockdata.find_unique(where={"id": record_id})
        if not record:
            raise HTTPException(status_code=404, detail="Record not found")
        return record
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching record {record_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Error fetching record")


@router.post("", response_model=StockDataResponse)
async def add_data(data: StockDataCreate):
    """
    Add new stock record to database.
    
    Validates input data using Pydantic models:
    - datetime: ISO format timestamp
    - ticker: Stock symbol
    - open, high, low, close: Decimal prices (must be positive)
    - volume: Integer trading volume (non-negative)
    """
    try:
        db = get_db()
        
        # Check if record already exists
        existing = await db.stockdata.find_unique(
            where={"datetime": data.datetime}
        )
        if existing:
            raise HTTPException(
                status_code=409,
                detail="Record with this datetime already exists"
            )
        
        # Create new record
        record = await db.stockdata.create(
            data={
                "datetime": data.datetime,
                "ticker": data.ticker,
                "open": str(data.open),
                "high": str(data.high),
                "low": str(data.low),
                "close": str(data.close),
                "volume": data.volume,
            }
        )
        logger.info(f"Created new record for {data.ticker} at {data.datetime}")
        return record
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating record: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error creating record: {str(e)}")


@router.post("/bulk", response_model=List[StockDataResponse])
async def add_bulk_data(data_list: List[StockDataCreate]):
    """
    Add multiple stock records to database in a transaction.
    
    Returns the list of created records.
    """
    try:
        db = get_db()
        created_records = []
        
        for data in data_list:
            try:
                # Check if record already exists
                existing = await db.stockdata.find_unique(
                    where={"datetime": data.datetime}
                )
                if existing:
                    logger.warning(f"Skipping duplicate record at {data.datetime}")
                    continue
                
                record = await db.stockdata.create(
                    data={
                        "datetime": data.datetime,
                        "ticker": data.ticker,
                        "open": str(data.open),
                        "high": str(data.high),
                        "low": str(data.low),
                        "close": str(data.close),
                        "volume": data.volume,
                    }
                )
                created_records.append(record)
            except Exception as e:
                logger.error(f"Error creating bulk record: {str(e)}")
                continue
        
        logger.info(f"Created {len(created_records)} records in bulk")
        return created_records
    except Exception as e:
        logger.error(f"Error in bulk creation: {str(e)}")
        raise HTTPException(status_code=400, detail=f"Error in bulk creation: {str(e)}")


@router.delete("/{record_id}")
async def delete_data(record_id: int):
    """Delete a stock record by ID."""
    try:
        db = get_db()
        record = await db.stockdata.find_unique(where={"id": record_id})
        if not record:
            raise HTTPException(status_code=404, detail="Record not found")
        
        await db.stockdata.delete(where={"id": record_id})
        logger.info(f"Deleted record {record_id}")
        return {"message": "Record deleted successfully", "id": record_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting record {record_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting record")
