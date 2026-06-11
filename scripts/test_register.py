#!/usr/bin/env python3
"""Test user registration via Flask test client"""
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.app import app
from backend.models.models import init_db, init_recovery_db

init_db(); init_recovery_db()
client = app.test_client()
# GET page
r = client.get('/user_register')
print('GET /user_register', r.status_code)
# POST registration
r2 = client.post('/user_register', data={'username':'testuserX','password':'pass123'}, follow_redirects=True)
print('POST /user_register', r2.status_code)
print(r2.data.decode()[:800])
# Check users
import sqlite3
conn = sqlite3.connect('recovery.db')
print('Users:', conn.execute('SELECT id,username,role FROM users').fetchall())
conn.close()
