#!/usr/bin/env python
"""Quick visual summary of the flagged patients system status"""

import sqlite3

print("\n" + "="*80)
print("FLAGGED PATIENTS SYSTEM - CURRENT STATUS".center(80))
print("="*80)

conn = sqlite3.connect('recovery.db')
cursor = conn.cursor()

# Get alert statistics
cursor.execute('SELECT COUNT(*) FROM Alert')
total_alerts = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM Alert WHERE resolved = 0')
unresolved_alerts = cursor.fetchone()[0]

cursor.execute('SELECT COUNT(*) FROM Alert WHERE resolved = 1')
resolved_alerts = cursor.fetchone()[0]

print(f"\n📊 ALERT STATISTICS:")
print(f"   Total Alerts: {total_alerts}")
print(f"   Unresolved: {unresolved_alerts} (🚨 These show in Flagged Patients)")
print(f"   Resolved: {resolved_alerts}")

# Get flagged patients
cursor.execute('''
    SELECT a.patient_id, p.name, COUNT(*) as cnt
    FROM Alert a
    LEFT JOIN Patient p ON a.patient_id = p.id
    WHERE a.resolved = 0
    GROUP BY a.patient_id
''')
flagged = cursor.fetchall()

print(f"\n👥 FLAGGED PATIENTS ({len(flagged)}):")
if flagged:
    for patient_id, name, count in flagged:
        print(f"   Patient {patient_id}: {name or 'Unknown'} ({count} unresolved alert{'s' if count != 1 else ''})")
else:
    print("   None - all patients have resolved alerts! ✓")

# Show latest alerts
print(f"\n📬 RECENT ALERTS:")
cursor.execute('''
    SELECT patient_id, alert_type, message, created_at 
    FROM Alert 
    ORDER BY created_at DESC 
    LIMIT 5
''')
recent = cursor.fetchall()

for patient_id, alert_type, message, timestamp in recent:
    msg_preview = (message[:40] + "...") if len(message) > 40 else message
    print(f"   [{alert_type:10}] Patient {patient_id}: {msg_preview} ({timestamp})")

conn.close()

print("\n" + "="*80)
print("✅ SYSTEM OPERATIONAL".center(80))
print("="*80)
print("\nTo test the full flow:")
print("1. Run the app:     python run.py")
print("2. Register user:   Go to /user_register")
print("3. Send alert:      Fill Emergency Alert form on user dashboard")
print("4. View as admin:   Login to /admin_login, click Flagged Patients")
print("\n" + "="*80 + "\n")
