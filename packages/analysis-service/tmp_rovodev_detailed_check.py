import sqlite3

conn = sqlite3.connect('analysis.db')
cursor = conn.cursor()

# Get detailed breakdown by ticker and level type
cursor.execute('''
    SELECT ticker, name, COUNT(*) as count 
    FROM levels 
    GROUP BY ticker, name 
    ORDER BY ticker, name
''')

print("Detailed breakdown by ticker and level type:")
print("-" * 60)

current_ticker = None
ticker_total = 0
grand_total = 0

for row in cursor.fetchall():
    ticker, name, count = row
    
    if current_ticker != ticker:
        if current_ticker is not None:
            print(f"  {current_ticker} TOTAL: {ticker_total}")
            print("-" * 60)
        current_ticker = ticker
        ticker_total = 0
    
    print(f"  {ticker} - {name}: {count}")
    ticker_total += count
    grand_total += count

if current_ticker is not None:
    print(f"  {current_ticker} TOTAL: {ticker_total}")
    print("-" * 60)

print(f"\nGRAND TOTAL: {grand_total}")

# Expected counts
print("\n" + "=" * 60)
print("EXPECTED COUNTS (based on your description):")
print("=" * 60)
print("Each ticker should have:")
print("  - Call Resistance: 1")
print("  - Call Resistance 0DTE: 1")
print("  - Put Support: 1")
print("  - Put Support 0DTE: 1")
print("  - GEX 1, 2, 3, 4: 4")
print("  - Gamma Wall 0DTE: 1")
print("  - HVL: 1")
print("  - HVL 0DTE: 1")
print("  - Blind Spots: 10")
print("  - 1D Max: 1")
print("  - 1D Min: 1")
print("  TOTAL PER TICKER: 23")
print("  TOTAL FOR 5 TICKERS: 115")

conn.close()
