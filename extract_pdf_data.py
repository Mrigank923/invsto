"""Extract and parse HINDALCO data from PDF."""
import re
from datetime import datetime
from decimal import Decimal

def extract_hindalco_data():
    """Extract HINDALCO OHLCV data from PDF."""
    
    # Read the extracted text
    with open('/home/zoro/Downloads/HINDALCO.pdf.txt', 'r') as f:
        content = f.read()
    
    # Extract dates
    dates = re.findall(r'(\d{4}-\d{2}-\d{2})', content)
    
    # Extract all numeric values (prices and volume)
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
    
    # Reconstruct data - should have 4 or 5 values per date
    # (open, high, low, close, volume) or just (open, high, low, close)
    values_per_date = len(numeric_section) // len(dates) if dates else 0
    
    print(f"Found {len(dates)} dates")
    print(f"Found {len(numeric_section)} numeric values")
    print(f"Values per date: {values_per_date}")
    
    data = []
    
    if values_per_date == 4:
        # Format: open, high, low, close
        for i in range(len(dates)):
            idx = i * 4
            date = dates[i]
            open_price = numeric_section[idx]
            high_price = numeric_section[idx + 1]
            low_price = numeric_section[idx + 2]
            close_price = numeric_section[idx + 3]
            
            # Default volume (can be updated later if available)
            volume = 1000000
            
            record = {
                "datetime": f"{date}T10:00:00",
                "ticker": "HINDALCO",
                "open": Decimal(str(open_price)),
                "high": Decimal(str(high_price)),
                "low": Decimal(str(low_price)),
                "close": Decimal(str(close_price)),
                "volume": volume,
            }
            data.append(record)
    
    return data


if __name__ == "__main__":
    # First extract the text from PDF
    import subprocess
    try:
        result = subprocess.run(
            ['pdftotext', '/home/zoro/Downloads/HINDALCO.pdf', '/home/zoro/Downloads/HINDALCO.pdf.txt'],
            capture_output=True,
            text=True
        )
        print("PDF extracted successfully")
    except Exception as e:
        print(f"Error extracting PDF: {e}")
    
    # Now extract the data
    data = extract_hindalco_data()
    
    print(f"\nExtracted {len(data)} records")
    print("\nFirst 5 records:")
    for i, record in enumerate(data[:5]):
        print(f"{i+1}. {record}")
    
    print("\nLast 5 records:")
    for i, record in enumerate(data[-5:]):
        print(f"{len(data)-4+i}. {record}")
