"""Run after uploading a complete image set: python VERIFY_AFTER_UPLOAD.py [YYYY-MM-DD]."""
from collections import Counter
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).with_name('analysis.db')
if not DB.exists():
    raise SystemExit(f'No database found: {DB}')

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
try:
    date = sys.argv[1] if len(sys.argv) > 1 else conn.execute(
        'SELECT MAX(analysis_date) FROM levels'
    ).fetchone()[0]
    if not date:
        raise SystemExit('Database contains no levels.')
    rows = [dict(r) for r in conn.execute(
        'SELECT * FROM levels WHERE analysis_date=? ORDER BY id', (date,)
    ).fetchall()]
finally:
    conn.close()

print(f'Analysis date: {date}')
print(f'Total levels: {len(rows)}')
print('Target ticker counts:', dict(Counter(r.get('ticker') for r in rows)))
print('Source ticker counts:', dict(Counter((r.get('source_ticker') or r.get('ticker')) for r in rows)))
anchors = [r for r in rows if r.get('name') in ('1D Max', '1D Min')]
print(f'1D Min/Max anchors: {len(anchors)}')
for row in anchors:
    print(f"  {row.get('source_ticker') or row.get('ticker')} {row['name']}: {row['value']}")

expected = 161 if len(rows) > 115 else 115
if len(rows) == expected:
    print('PASS: complete analysis set is loaded.')
else:
    print(f'FAIL: expected 115 for NQ/ES or 161 for YM, found {len(rows)}.')
