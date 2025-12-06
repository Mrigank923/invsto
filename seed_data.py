"""Database seeding script to populate initial data."""
import asyncio
from prisma import Prisma
from decimal import Decimal
import re
from datetime import datetime


def extract_hindalco_data_from_pdf():
    """Extract HINDALCO OHLCV data from PDF file."""
    
    try:
        # First, extract text from PDF
        import subprocess
        try:
            subprocess.run(
                ['pdftotext', '/home/zoro/Downloads/HINDALCO.pdf', '/tmp/hindalco_temp.txt'],
                capture_output=True,
                text=True,
                timeout=30
            )
        except Exception as e:
            print(f"Warning: Could not extract PDF: {e}")
            print("Using sample data instead...")
            from sample_data import SAMPLE_DATA
            return SAMPLE_DATA
        
        # Read the extracted text
        with open('/tmp/hindalco_temp.txt', 'r') as f:
            content = f.read()
        
        # Extract dates
        dates = re.findall(r'(\d{4}-\d{2}-\d{2})', content)
        
        # Extract all numeric values (prices)
        lines = content.split('\n')
        numeric_section = []
        
        for line in lines:
            line_stripped = line.strip()
            if line_stripped and not any(c.isalpha() for c in line_stripped):
                try:
                    val = float(line_stripped)
                    numeric_section.append(val)
                except:
                    pass
        
        # Reconstruct data - 4 values per date (open, high, low, close)
        values_per_date = len(numeric_section) // len(dates) if dates else 0
        
        data = []
        
        if values_per_date == 4:
            for i in range(len(dates)):
                idx = i * 4
                date = dates[i]
                open_price = numeric_section[idx]
                high_price = numeric_section[idx + 1]
                low_price = numeric_section[idx + 2]
                close_price = numeric_section[idx + 3]
                
                # Validate OHLC relationships
                if not (high_price >= max(open_price, close_price, low_price)):
                    high_price = max(open_price, close_price, low_price)
                if not (low_price <= min(open_price, close_price, high_price)):
                    low_price = min(open_price, close_price, high_price)
                
                record = {
                    "datetime": datetime.strptime(f"{date}T10:00:00", "%Y-%m-%dT%H:%M:%S"),
                    "ticker": "HINDALCO",
                    "open": Decimal(str(round(open_price, 2))),
                    "high": Decimal(str(round(high_price, 2))),
                    "low": Decimal(str(round(low_price, 2))),
                    "close": Decimal(str(round(close_price, 2))),
                    "volume": 1000000,
                }
                data.append(record)
        
        print(f"✓ Successfully extracted {len(data)} records from PDF")
        return data
        
    except Exception as e:
        print(f"Error extracting PDF data: {e}")
        print("Falling back to sample data...")
        from sample_data import SAMPLE_DATA
        return SAMPLE_DATA


async def seed():
    """Seed the database with HINDALCO data."""
    db = Prisma()
    await db.connect()
    
    try:
        # Extract data from PDF or use sample data
        data_to_seed = extract_hindalco_data_from_pdf()
        
        # Clear existing data
        deleted = await db.stockdata.delete_many({})
        print(f"Cleared {deleted} existing records")
        
        # Insert data in batches
        batch_size = 100
        total_created = 0
        
        for i in range(0, len(data_to_seed), batch_size):
            batch = data_to_seed[i:i+batch_size]
            batch_created = 0
            
            for record in batch:
                try:
                    await db.stockdata.create(
                        data={
                            "datetime": record["datetime"],
                            "ticker": record["ticker"],
                            "open": str(record["open"]),
                            "high": str(record["high"]),
                            "low": str(record["low"]),
                            "close": str(record["close"]),
                            "volume": record["volume"],
                        }
                    )
                    batch_created += 1
                except Exception as e:
                    # Skip duplicates or invalid records
                    continue
            
            total_created += batch_created
            progress = min(i + batch_size, len(data_to_seed))
            print(f"Progress: {progress}/{len(data_to_seed)} records inserted")
        
        print(f"\n✓ Successfully inserted {total_created} records")
        
        # Verify data
        count = await db.stockdata.count()
        print(f"✓ Total records in database: {count}")
        
        # Show date range
        first = await db.stockdata.find_first(order_by={"datetime": "asc"})
        last = await db.stockdata.find_first(order_by={"datetime": "desc"})
        
        if first and last:
            print(f"✓ Date range: {first['datetime']} to {last['datetime']}")
        
    except Exception as e:
        print(f"Error during seeding: {e}")
        raise
    finally:
        await db.disconnect()


if __name__ == "__main__":
    asyncio.run(seed())
