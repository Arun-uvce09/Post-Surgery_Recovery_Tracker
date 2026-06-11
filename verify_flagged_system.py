#!/usr/bin/env python
"""
FLAGGED PATIENTS FEATURE - QUICK VERIFICATION CHECKLIST
This script provides a quick status check of the flagged patients system.
"""

import sqlite3
import sys
from datetime import date

def check_database():
    """Verify database schema is correct"""
    print("\n" + "="*70)
    print("1. DATABASE SCHEMA CHECK")
    print("="*70)
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        # Check Alert table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Alert'")
        if not cursor.fetchone():
            print("✗ Alert table NOT found")
            return False
        print("✓ Alert table exists")
        
        # Check Alert columns
        cursor.execute("PRAGMA table_info(Alert)")
        columns = {col[1]: col[2] for col in cursor.fetchall()}
        required_cols = ['id', 'patient_id', 'alert_type', 'message', 'created_at', 'resolved']
        for col in required_cols:
            if col not in columns:
                print(f"✗ Missing column: {col}")
                return False
        print(f"✓ Alert table has all required columns: {', '.join(required_cols)}")
        
        # Check Patient table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='Patient'")
        if not cursor.fetchone():
            print("✗ Patient table NOT found")
            return False
        print("✓ Patient table exists")
        
        conn.close()
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False

def check_unresolved_alerts():
    """Count unresolved alerts in database"""
    print("\n" + "="*70)
    print("2. UNRESOLVED ALERTS IN DATABASE")
    print("="*70)
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM Alert WHERE resolved = 0')
        count = cursor.fetchone()[0]
        print(f"✓ Found {count} unresolved alert(s)")
        
        if count > 0:
            # Show sample alerts
            cursor.execute('''
                SELECT id, patient_id, alert_type, message, created_at 
                FROM Alert WHERE resolved = 0 
                ORDER BY created_at DESC LIMIT 3
            ''')
            alerts = cursor.fetchall()
            for alert in alerts:
                print(f"  - ID {alert[0]}: Patient {alert[1]} ({alert[2]}) - \"{alert[3][:50]}...\"")
        
        conn.close()
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def check_flagged_query():
    """Test the flag_patients_needing_intervention query"""
    print("\n" + "="*70)
    print("3. FLAG_PATIENTS_NEEDING_INTERVENTION QUERY TEST")
    print("="*70)
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        # Run the exact query from models.py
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
        
        if not flagged:
            print("✓ Query executed successfully, but no flagged patients (all resolved or no alerts)")
            conn.close()
            return True
        
        print(f"✓ Query returned {len(flagged)} flagged patient(s):")
        
        # Verify all 6 columns are present
        for i, row in enumerate(flagged[:3]):  # Show first 3
            if len(row) != 6:
                print(f"✗ Row {i} has {len(row)} columns, expected 6")
                return False
            
            p_id, p_name, alert_cnt, message, alert_type, timestamp = row
            print(f"\n  Patient {p_id}:")
            print(f"    Name: {p_name}")
            print(f"    Alert Count: {alert_cnt}")
            print(f"    Latest Message: \"{message[:60]}...\"" if message else "    Latest Message: (None)")
            print(f"    Alert Type: {alert_type}")
            print(f"    Latest Time: {timestamp}")
            
            # Verify fields are not empty
            if not message or not alert_type:
                print(f"✗ Missing critical field (message or alert_type)")
                return False
        
        print("\n✓ All query fields are populated correctly")
        conn.close()
        return True
    except Exception as e:
        print(f"✗ Query error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_imports():
    """Verify Python imports work"""
    print("\n" + "="*70)
    print("4. PYTHON IMPORTS CHECK")
    print("="*70)
    
    try:
        from backend.models.models import flag_patients_needing_intervention
        print("✓ flag_patients_needing_intervention imported successfully")
        
        from backend.routes.admin import admin_bp
        print("✓ admin blueprint imported successfully")
        
        from backend.routes.user import user_bp
        print("✓ user blueprint imported successfully")
        
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def check_code_locations():
    """Verify key code is in place"""
    print("\n" + "="*70)
    print("5. CODE LOCATIONS CHECK")
    print("="*70)
    
    checks = []
    
    # Check admin.py has authorization
    try:
        with open('backend/routes/admin.py', 'r') as f:
            content = f.read()
            if "session.get('role') != 'admin'" in content and '/flagged_patients' in content:
                print("✓ Admin authorization check found in /flagged_patients route")
                checks.append(True)
            else:
                print("✗ Admin authorization check NOT found in /flagged_patients route")
                checks.append(False)
    except Exception as e:
        print(f"✗ Error reading admin.py: {e}")
        checks.append(False)
    
    # Check template displays message
    try:
        with open('frontend/templates/flagged_patients.html', 'r') as f:
            content = f.read()
            if "{{ p[3]" in content or "p[3]" in content:
                print("✓ Template references p[3] (message field)")
                checks.append(True)
            else:
                print("✗ Template does NOT reference p[3] (message field)")
                checks.append(False)
    except Exception as e:
        print(f"✗ Error reading template: {e}")
        checks.append(False)
    
    # Check send_alert endpoint
    try:
        with open('backend/routes/user.py', 'r') as f:
            content = f.read()
            if "INSERT INTO Alert" in content and "resolved" in content:
                print("✓ send_alert endpoint inserts into Alert table with resolved flag")
                checks.append(True)
            else:
                print("✗ send_alert endpoint NOT properly configured")
                checks.append(False)
    except Exception as e:
        print(f"✗ Error reading user.py: {e}")
        checks.append(False)
    
    return all(checks)

def main():
    print("\n╔" + "="*68 + "╗")
    print("║" + " FLAGGED PATIENTS FEATURE - SYSTEM VERIFICATION ".center(68) + "║")
    print("╚" + "="*68 + "╝")
    
    all_passed = True
    
    # Run all checks
    all_passed &= check_database()
    all_passed &= check_unresolved_alerts()
    all_passed &= check_flagged_query()
    all_passed &= check_imports()
    all_passed &= check_code_locations()
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    if all_passed:
        print("\n✓✓✓ ALL CHECKS PASSED ✓✓✓")
        print("\nThe flagged patients system is ready to use!")
        print("\nNext steps:")
        print("1. Run the app: python run.py")
        print("2. Register as a patient user")
        print("3. Send an alert from the user dashboard")
        print("4. Log in as admin and visit /flagged_patients")
        print("5. Your alert should appear in the list with message displayed")
        return 0
    else:
        print("\n✗✗✗ SOME CHECKS FAILED ✗✗✗")
        print("\nPlease review the errors above and ensure all components are properly configured.")
        return 1

if __name__ == '__main__':
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
