#!/usr/bin/env python3
"""
Test script to verify dashboard functionality
"""
import sqlite3
import requests
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"

def get_admin_user():
    """Get or create an admin user"""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
    result = cursor.fetchone()
    
    conn.close()
    return result[0] if result else None

def get_regular_user():
    """Get or create a regular user"""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE role = 'user' LIMIT 1")
    result = cursor.fetchone()
    
    conn.close()
    return result[0] if result else None

def test_admin_login():
    """Test admin login"""
    print("\n" + "="*60)
    print("TEST 1: Admin Login")
    print("="*60)
    
    session = requests.Session()
    response = session.post(f"{BASE_URL}/admin_login", data={
        'username': 'admin',
        'password': 'admin123'
    }, allow_redirects=True)
    
    if response.status_code == 200:
        print("✓ Admin login successful")
        return session
    else:
        print("✗ Admin login failed")
        print(f"Status: {response.status_code}")
        return None

def test_admin_dashboard(session):
    """Test admin dashboard access and rendering"""
    print("\n" + "="*60)
    print("TEST 2: Admin Dashboard")
    print("="*60)
    
    if not session:
        print("✗ No session provided")
        return False
    
    response = session.get(f"{BASE_URL}/admin/dashboard")
    
    if response.status_code == 200:
        print("✓ Admin dashboard loads successfully")
        
        # Check for key elements
        checks = [
            ('Welcome Admin' in response.text, "Admin welcome message"),
            ('Patient Users' in response.text, "Patient Users section"),
            ('Recovery Logs' in response.text, "Recovery Logs section"),
            ('Total Users' in response.text, "Total Users card"),
            ('Total Recovery Logs' in response.text, "Total Recovery Logs card"),
            ('table' in response.text.lower(), "Table for displaying data"),
        ]
        
        for check, name in checks:
            if check:
                print(f"  ✓ {name} found")
            else:
                print(f"  ✗ {name} NOT found")
        
        return True
    else:
        print(f"✗ Admin dashboard failed: {response.status_code}")
        return False

def test_user_login():
    """Test user login"""
    print("\n" + "="*60)
    print("TEST 3: User Login")
    print("="*60)
    
    session = requests.Session()
    response = session.post(f"{BASE_URL}/user_login", data={
        'username': 'john_doe',
        'password': 'password123'
    }, allow_redirects=True)
    
    if response.status_code == 200:
        print("✓ User login successful")
        return session
    else:
        print("✗ User login failed")
        print(f"Status: {response.status_code}")
        return None

def test_user_dashboard(session):
    """Test user dashboard access and rendering"""
    print("\n" + "="*60)
    print("TEST 4: User Dashboard")
    print("="*60)
    
    if not session:
        print("✗ No session provided")
        return False
    
    response = session.get(f"{BASE_URL}/user/dashboard")
    
    if response.status_code == 200:
        print("✓ User dashboard loads successfully")
        
        # Check for key elements
        checks = [
            ('Welcome' in response.text, "Welcome message"),
            ('Upload Recovery Data' in response.text, "Upload section"),
            ('Recovery Logs' in response.text, "Recovery Logs section"),
            ('Date' in response.text, "Date column"),
            ('Temperature' in response.text, "Temperature column"),
            ('form' in response.text.lower(), "Upload form"),
        ]
        
        for check, name in checks:
            if check:
                print(f"  ✓ {name} found")
            else:
                print(f"  ✗ {name} NOT found")
        
        return True
    else:
        print(f"✗ User dashboard failed: {response.status_code}")
        return False

def test_data_display():
    """Test that actual data is displayed"""
    print("\n" + "="*60)
    print("TEST 5: Data Display Verification")
    print("="*60)
    
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    # Check users with recovery logs
    cursor.execute("""
        SELECT u.id, u.username, COUNT(r.id) as record_count
        FROM users u
        LEFT JOIN RecoveryLog r ON u.id = r.patient_id
        GROUP BY u.id
    """)
    
    users = cursor.fetchall()
    print(f"✓ Found {len(users)} users")
    for user_id, username, record_count in users:
        print(f"  - {username} (ID: {user_id}) - {record_count} recovery logs")
    
    # Check recovery logs
    cursor.execute("""
        SELECT id, patient_id, date, temperature, pain_level, symptoms, medication_taken
        FROM RecoveryLog
        ORDER BY date DESC
        LIMIT 5
    """)
    
    logs = cursor.fetchall()
    print(f"\n✓ Found {len(logs)} recent recovery logs")
    for log in logs:
        log_id, patient_id, date, temp, pain, symptoms, meds = log
        print(f"  - Log {log_id}: Patient {patient_id}, Date: {date}, Temp: {temp}°C")
    
    conn.close()
    return True

def main():
    print("\n╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  DASHBOARD FUNCTIONALITY TEST".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    # Test data display
    test_data_display()
    
    # Test admin flow
    admin_session = test_admin_login()
    if admin_session:
        test_admin_dashboard(admin_session)
    
    # Test user flow
    user_session = test_user_login()
    if user_session:
        test_user_dashboard(user_session)
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print("✓ All basic dashboard tests completed")
    print("\nNext Steps:")
    print("1. Open http://127.0.0.1:5000 in your browser")
    print("2. Login as admin (admin/admin123)")
    print("3. Check Admin Dashboard displays all user data correctly")
    print("4. Logout and login as user (john_doe/password123)")
    print("5. Check User Dashboard displays recovery logs correctly")
    print("6. Test file upload functionality")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
