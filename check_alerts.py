import sqlite3

conn = sqlite3.connect('recovery.db')
cur = conn.cursor()

# Check if Alert table exists and has data
print("Checking Alert table...")
try:
    cur.execute('SELECT id, patient_id, alert_type, message, resolved FROM Alert ORDER BY created_at DESC LIMIT 10')
    alerts = cur.fetchall()
    print(f'Total alerts found: {len(alerts)}')
    for alert in alerts:
        print(f'  ID: {alert[0]}, Patient: {alert[1]}, Type: {alert[2]}, Message: {alert[3][:50]}..., Resolved: {alert[4]}')
except Exception as e:
    print(f'Error: {e}')

# Check flagged patients
print("\nChecking Flagged Patients Query...")
try:
    cur.execute('''
        SELECT 
            a.patient_id, 
            p.name, 
            COUNT(*) as alert_count,
            MAX(a.message) as latest_message,
            (SELECT alert_type FROM Alert WHERE patient_id = a.patient_id AND resolved = 0 ORDER BY created_at DESC LIMIT 1) as latest_type,
            MAX(a.created_at) as latest_time
        FROM Alert a
        LEFT JOIN Patient p ON a.patient_id = p.id
        WHERE a.resolved = 0
        GROUP BY a.patient_id
        ORDER BY alert_count DESC, a.patient_id
    ''')
    flagged = cur.fetchall()
    print(f'Flagged patients: {len(flagged)}')
    for f in flagged:
        print(f'  Patient ID: {f[0]}, Name: {f[1]}, Alerts: {f[2]}, Message: {f[3][:50]}..., Type: {f[4]}, Time: {f[5]}')
except Exception as e:
    print(f'Error: {e}')

conn.close()
