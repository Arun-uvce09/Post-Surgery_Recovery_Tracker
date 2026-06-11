from backend.models.models import create_user
from backend.app import app
import sqlite3
from datetime import date

# ensure admin exists
try:
    create_user('admin','admin123','admin')
except Exception:
    pass

# create test patient user and patient row
try:
    create_user('flagtest','pw','user')
except Exception:
    pass
conn = sqlite3.connect('recovery.db')
cur = conn.cursor()
cur.execute("SELECT id FROM Patient WHERE name = ?", ('flagtest',))
row = cur.fetchone()
if not row:
    cur.execute("INSERT INTO Patient (name) VALUES (?)", ('flagtest',))
    pid = cur.lastrowid
else:
    pid = row[0]
conn.commit()
# insert 3 abnormal RecoveryLog entries to trigger alerts
for i in range(3):
    cur.execute('''INSERT INTO RecoveryLog (patient_id, log_date, temperature, medication_taken) VALUES (?, ?, ?, 1)''', (pid, date.today().isoformat(), 39.0+i))
conn.commit()
conn.close()

with app.test_client() as c:
    # login as admin
    c.post('/admin_login', data={'username':'admin','password':'admin123'})
    rv = c.get('/flagged_patients')
    print('flagged page status', rv.status_code)
    data = rv.data.decode()
    print(data[:2000])
