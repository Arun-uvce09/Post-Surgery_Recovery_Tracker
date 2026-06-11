# create user and test adding followup via user endpoint
from backend.models.models import create_user
import sqlite3
import requests

username='test_user'
password='testpass'

# create user if not exists
conn=sqlite3.connect('recovery.db')
cur=conn.cursor()
cur.execute('SELECT id FROM users WHERE username=?',(username,))
if not cur.fetchone():
    try:
        create_user(username,password,'user')
        print('Created user')
    except Exception as e:
        print('create_user error:',e)
else:
    print('User already exists')
# ensure Patient row
cur.execute('SELECT id FROM Patient WHERE name=?',(username,))
if not cur.fetchone():
    cur.execute('INSERT INTO Patient (name) VALUES (?)',(username,))
    conn.commit()
    print('Created Patient row')
conn.close()

# login via requests and post followup
s=requests.Session()
BASE='http://127.0.0.1:5000'
r=s.post(BASE+'/user_login', data={'username':username,'password':password})
print('Login status', r.status_code)
r2=s.post(BASE+'/user/add_followup', data={'next_visit_date':'2025-12-15','notes':'Need checkup'})
print('Add followup status', r2.status_code)
r3=s.get(BASE+'/user/dashboard')
print('Dashboard contains 2025-12-15?', '2025-12-15' in r3.text)
