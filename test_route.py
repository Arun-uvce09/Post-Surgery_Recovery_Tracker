#!/usr/bin/env python
"""
Test script to diagnose the flagged_patients route issue.
"""

import sqlite3
import sys
sys.path.insert(0, '.')

def test_flagged_route():
    print("\n" + "="*70)
    print("TESTING FLAGGED PATIENTS ROUTE")
    print("="*70)
    
    # First, manually test the query
    print("\n[1] Testing flag_patients_needing_intervention() query...")
    from backend.models.models import flag_patients_needing_intervention
    
    try:
        flagged = flag_patients_needing_intervention()
        print(f"✓ Query executed successfully, returned {len(flagged)} flagged patients")
        
        if flagged:
            print("\nFlagged patients:")
            for row in flagged:
                print(f"  - Patient {row[0]} ({row[1]}): {row[2]} alerts, latest: '{row[3]}'")
        else:
            print("  No flagged patients found")
    except Exception as e:
        print(f"✗ Error executing query: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Test the route with Flask test client
    print("\n[2] Testing /flagged_patients route with Flask test client...")
    try:
        from backend.app import app
        
        app.config['TESTING'] = True
        client = app.test_client()
        
        # Try accessing without auth
        response = client.get('/flagged_patients')
        print(f"  Without auth: Status {response.status_code}")
        if response.status_code == 302:
            print(f"    ✓ Redirected to login (expected)")
        
        # Try accessing with admin session
        with client.session_transaction() as sess:
            sess['username'] = 'admin'
            sess['role'] = 'admin'
        
        response = client.get('/flagged_patients')
        print(f"  With admin session: Status {response.status_code}")
        
        if response.status_code == 200:
            print(f"    ✓ Route accessible, page loaded")
            
            # Check if flagged patients appear in response
            response_text = response.data.decode('utf-8')
            
            # Check for key elements
            if 'Flagged Patients' in response_text:
                print(f"    ✓ Page title found")
            else:
                print(f"    ✗ Page title NOT found")
            
            if '<table' in response_text:
                print(f"    ✓ Table element found")
            else:
                print(f"    ✗ Table NOT found")
            
            # Check for patient data
            if 'testuser2' in response_text or 'Rajesh' in response_text or 'arun' in response_text:
                print(f"    ✓ Patient names found in response")
            else:
                print(f"    ⚠ Patient names NOT found - checking for any data...")
                
                # Show first 500 chars
                print(f"\n    First 500 chars of response:")
                print(f"    {response_text[:500]}")
            
            # Check for messages
            if 'chest pain' in response_text or 'xyz' in response_text or 'Test alert' in response_text:
                print(f"    ✓ Alert messages found in response")
            else:
                print(f"    ⚠ Alert messages NOT found in response")
        else:
            print(f"    ✗ Route returned {response.status_code}")
            print(f"    Response: {response.data.decode()[:200]}")
    
    except Exception as e:
        print(f"✗ Error testing route: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n" + "="*70)
    return True

if __name__ == '__main__':
    try:
        test_flagged_route()
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
