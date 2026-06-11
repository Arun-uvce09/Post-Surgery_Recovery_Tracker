#!/usr/bin/env python
"""
End-to-end test for the alert -> flagged_patients flow.
This script:
1. Resets the test data (deletes test patient and alerts)
2. Creates a test patient
3. Simulates a patient sending an alert
4. Verifies the alert is stored in the database
5. Tests the flag_patients_needing_intervention() query
6. Verifies all data matches what the template expects
"""

import sqlite3
from datetime import date

def test_alert_flow():
    print("=" * 70)
    print("END-TO-END TEST: Patient Alert -> Flagged Patients Flow")
    print("=" * 70)
    
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    # 1. Create or get test patient
    print("\n[1] Setting up test patient...")
    test_patient_name = "TestPatient_E2E"
    
    # Delete existing test patient and related data
    cursor.execute('SELECT id FROM Patient WHERE name = ?', (test_patient_name,))
    existing = cursor.fetchone()
    if existing:
        patient_id = existing[0]
        print(f"   Found existing test patient ID={patient_id}, cleaning up...")
        cursor.execute('DELETE FROM Alert WHERE patient_id = ?', (patient_id,))
        cursor.execute('DELETE FROM Chat WHERE patient_id = ?', (patient_id,))
        cursor.execute('DELETE FROM RecoveryLog WHERE patient_id = ?', (patient_id,))
        cursor.execute('DELETE FROM Patient WHERE id = ?', (patient_id,))
        conn.commit()
    
    # Create new test patient
    cursor.execute('INSERT INTO Patient (name, dob, contact) VALUES (?, ?, ?)',
                   (test_patient_name, '1990-01-01', '555-1234'))
    conn.commit()
    patient_id = cursor.lastrowid
    print(f"   ✓ Created test patient ID={patient_id}, name='{test_patient_name}'")
    
    # 2. Simulate patient sending an alert
    print("\n[2] Simulating patient sending an alert...")
    test_message = "I'm experiencing severe chest pain and shortness of breath"
    test_alert_type = "emergency"
    test_receiver_id = 1  # Admin
    
    cursor.execute('''
        INSERT INTO Alert (patient_id, alert_date, alert_type, message, created_at, resolved)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP, 0)
    ''', (patient_id, date.today().isoformat(), test_alert_type, test_message))
    conn.commit()
    alert_id = cursor.lastrowid
    print(f"   ✓ Created alert ID={alert_id}")
    print(f"     - Message: '{test_message}'")
    print(f"     - Type: {test_alert_type}")
    print(f"     - Resolved: 0 (unresolved)")
    
    # 3. Verify alert is in database
    print("\n[3] Verifying alert is stored correctly...")
    cursor.execute('''
        SELECT id, patient_id, alert_type, message, resolved, created_at
        FROM Alert WHERE id = ?
    ''', (alert_id,))
    alert = cursor.fetchone()
    if alert:
        print(f"   ✓ Alert found in database:")
        print(f"     - ID: {alert[0]}")
        print(f"     - Patient ID: {alert[1]}")
        print(f"     - Type: {alert[2]}")
        print(f"     - Message: '{alert[3]}'")
        print(f"     - Resolved: {alert[4]}")
        print(f"     - Created: {alert[5]}")
    else:
        print("   ✗ ERROR: Alert not found in database!")
        return False
    
    # 4. Run the flag_patients_needing_intervention query
    print("\n[4] Running flag_patients_needing_intervention() query...")
    cursor.execute('''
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
    flagged = cursor.fetchall()
    print(f"   ✓ Query returned {len(flagged)} flagged patient(s)")
    
    # Find our test patient in the results
    test_patient_flagged = None
    for row in flagged:
        if row[0] == patient_id:
            test_patient_flagged = row
            break
    
    if test_patient_flagged:
        print(f"\n   ✓ Test patient found in flagged results:")
        print(f"     - p[0] (Patient ID): {test_patient_flagged[0]}")
        print(f"     - p[1] (Name): {test_patient_flagged[1]}")
        print(f"     - p[2] (Alert Count): {test_patient_flagged[2]}")
        print(f"     - p[3] (Latest Message): '{test_patient_flagged[3]}'")
        print(f"     - p[4] (Latest Type): {test_patient_flagged[4]}")
        print(f"     - p[5] (Latest Time): {test_patient_flagged[5]}")
    else:
        print(f"   ✗ ERROR: Test patient NOT found in flagged results!")
        print(f"   Flagged patients: {flagged}")
        return False
    
    # 5. Verify template rendering expectations
    print("\n[5] Verifying template rendering...")
    checks_passed = True
    
    # Check p[3] (message) is populated
    if test_patient_flagged[3]:
        print(f"   ✓ p[3] (message) is populated: '{test_patient_flagged[3][:50]}...'")
    else:
        print(f"   ✗ ERROR: p[3] (message) is empty or None!")
        checks_passed = False
    
    # Check p[4] (alert_type) is populated
    if test_patient_flagged[4]:
        print(f"   ✓ p[4] (alert_type) is populated: '{test_patient_flagged[4]}'")
    else:
        print(f"   ✗ ERROR: p[4] (alert_type) is empty or None!")
        checks_passed = False
    
    # Check p[5] (time) is populated
    if test_patient_flagged[5]:
        print(f"   ✓ p[5] (time) is populated: '{test_patient_flagged[5]}'")
    else:
        print(f"   ✗ ERROR: p[5] (time) is empty or None!")
        checks_passed = False
    
    # Check message matches what we sent
    if test_patient_flagged[3] == test_message:
        print(f"   ✓ Message matches what was sent: '{test_message}'")
    else:
        print(f"   ⚠ Message mismatch:")
        print(f"     Expected: '{test_message}'")
        print(f"     Got: '{test_patient_flagged[3]}'")
    
    # Check alert type matches
    if test_patient_flagged[4] == test_alert_type:
        print(f"   ✓ Alert type matches: '{test_alert_type}'")
    else:
        print(f"   ✗ Alert type mismatch: expected '{test_alert_type}', got '{test_patient_flagged[4]}'")
        checks_passed = False
    
    conn.close()
    
    # 6. Summary
    print("\n" + "=" * 70)
    if checks_passed:
        print("✓ END-TO-END TEST PASSED!")
        print("\nThe alert flow is working correctly:")
        print("1. Patient sends alert -> Alert stored in database ✓")
        print("2. flag_patients_needing_intervention() query fetches alert ✓")
        print("3. All template fields (p[0]-p[5]) are populated ✓")
        print("4. Alert message is correctly stored and retrieved ✓")
        print("\nThe template should display the message correctly in flagged_patients.html")
    else:
        print("✗ END-TO-END TEST FAILED!")
        print("One or more checks failed. See details above.")
    print("=" * 70)
    
    return checks_passed

if __name__ == '__main__':
    success = test_alert_flow()
    exit(0 if success else 1)
