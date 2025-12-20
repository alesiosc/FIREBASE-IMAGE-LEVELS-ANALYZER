import sqlite3
import os

db_path = 'analysis.db'

if not os.path.exists(db_path):
    print("Database does not exist yet - upload an image first!")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Check value ranges for each ticker
    cursor.execute('SELECT ticker, MIN(value), MAX(value), COUNT(*) FROM levels GROUP BY ticker')
    print("Value ranges by ticker:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]:.2f} to {row[2]:.2f} ({row[3]} levels)")

    # Total count
    cursor.execute('SELECT COUNT(*) FROM levels')
    print(f"\nTotal levels: {cursor.fetchone()[0]}")
    
    # Show some ES levels specifically
    cursor.execute('SELECT name, value FROM levels WHERE ticker="ES" LIMIT 5')
    print("\nFirst 5 ES levels:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]}")

    conn.close()
