#!/usr/bin/env python3
import sqlite3
import os

db = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'recovery.db'))
print('DB path:', db)
if not os.path.exists(db):
    print('Database file not found')
    raise SystemExit(1)

conn = sqlite3.connect(db)
cur = conn.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table','view') ORDER BY name")
rows = cur.fetchall()
if not rows:
    print('No tables found in database')
else:
    print('Tables:')
    for r in rows:
        print(' -', r[0], '(', r[1], ')')
conn.close()
