import requests
import sqlite3
import sys

BASE = 'http://127.0.0.1:5000'

s = requests.Session()
print('Logging in as admin...')
r = s.post(BASE + '/admin_login', data={'username': 'admin', 'password': 'admin123'})
print('Login status:', r.status_code)

# find unresolved alert
conn = sqlite3.connect('recovery.db')
cur = conn.cursor()
cur.execute("SELECT id, patient_id, alert_date, alert_type, message FROM Alert WHERE resolved = 0 LIMIT 1")
row = cur.fetchone()
conn.close()

if not row:
    print('No unresolved alerts found.')
    sys.exit(0)

alert_id = row[0]
print('Found alert id:', alert_id)

print('Attempting to resolve alert via POST...')
r2 = s.post(f'{BASE}/admin/resolve_alert/{alert_id}')
print('Resolve response:', r2.status_code, r2.text)

# Verify in DB
conn = sqlite3.connect('recovery.db')
cur = conn.cursor()
cur.execute('SELECT resolved FROM Alert WHERE id = ?', (alert_id,))
res = cur.fetchone()
conn.close()
print('Resolved value in DB:', res[0] if res else 'missing')
