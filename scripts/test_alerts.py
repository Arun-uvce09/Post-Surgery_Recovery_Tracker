import sqlite3
import runpy

# Ensure DB and trigger are initialized
from backend.models.models import init_recovery_db
init_recovery_db()

conn = sqlite3.connect('recovery.db')
cur = conn.cursor()

# Create a patient row to use
cur.execute("SELECT id FROM Patient WHERE name = ?", ('alert_test_patient',))
row = cur.fetchone()
if row:
    pid = row[0]
else:
    cur.execute("INSERT INTO Patient (name) VALUES (?)", ('alert_test_patient',))
    pid = cur.lastrowid
    conn.commit()

print('Using patient id', pid)

# Clean any alerts for this test patient
cur.execute('DELETE FROM Alert WHERE patient_id = ?', (pid,))
conn.commit()

# Insert a RecoveryLog with medication_taken = 0 but normal vitals -> should NOT create alert
cur.execute("INSERT INTO RecoveryLog (patient_id, log_date, temperature, pain_level, symptoms, medication_taken) VALUES (?, date('now'), ?, ?, ?, ?)", (pid, 37.0, 3, 'No issues', 0))
conn.commit()
cur.execute('SELECT id, alert_type, message FROM Alert WHERE patient_id = ?', (pid,))
alerts = cur.fetchall()
print('Alerts after normal vitals + medication not taken (expected none):', alerts)

# Insert a RecoveryLog with high temperature -> should create alert
cur.execute("INSERT INTO RecoveryLog (patient_id, log_date, temperature, pain_level, symptoms, medication_taken) VALUES (?, date('now'), ?, ?, ?, ?)", (pid, 39.0, 4, 'Fever', 1))
conn.commit()
cur.execute('SELECT id, alert_type, message FROM Alert WHERE patient_id = ? ORDER BY id ASC', (pid,))
alerts = cur.fetchall()
print('Alerts after high temperature (expected one):', alerts)

# Insert a RecoveryLog with high pain -> should create alert
cur.execute("INSERT INTO RecoveryLog (patient_id, log_date, temperature, pain_level, symptoms, medication_taken) VALUES (?, date('now'), ?, ?, ?, ?)", (pid, 37.2, 9, 'Severe pain', 1))
conn.commit()
cur.execute('SELECT id, alert_type, message FROM Alert WHERE patient_id = ? ORDER BY id ASC', (pid,))
alerts = cur.fetchall()
print('Alerts after high pain (expected two alerts total):', alerts)

conn.close()
