#!/usr/bin/env python3
"""Test registration and login flow."""
import sys
sys.path.append('.')

import sqlite3
from backend.models.models import create_user, init_db
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

# Ensure DB tables exist
init_db()

# Test: Create a new test user
test_username = "testuser123"
test_password = "MyPassword123"

print(f"\n1. Creating user: {test_username}")
try:
    create_user(test_username, test_password, 'user')
    print("   ✓ User created successfully")
except Exception as e:
    print(f"   ✗ Error: {e}")

# Check what was stored
print(f"\n2. Checking stored user in DB:")
conn = sqlite3.connect('recovery.db')
cur = conn.cursor()
cur.execute("SELECT id, username, password, role FROM users WHERE username = ?", (test_username,))
row = cur.fetchone()
if row:
    print(f"   ID: {row[0]}")
    print(f"   Username: {row[1]}")
    print(f"   Password hash length: {len(row[2])}")
    print(f"   Role: {row[3]}")
    stored_hash = row[2]
else:
    print("   ✗ User not found in DB!")
    conn.close()
    sys.exit(1)

# Test: Try to verify password
print(f"\n3. Testing password verification:")
if bcrypt.check_password_hash(stored_hash, test_password):
    print(f"   ✓ Password matches! Login should work.")
else:
    print(f"   ✗ Password does NOT match! Login will fail.")
    print(f"   This means the hashed password was stored incorrectly.")

conn.close()
print("\n✓ Test complete")
