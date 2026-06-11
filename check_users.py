import sqlite3

conn = sqlite3.connect('recovery.db')
cur = conn.cursor()

# Get all users
cur.execute('SELECT id, username, role FROM users')
users = cur.fetchall()

print('All Users in System:')
for user in users:
    print(f'  ID: {user[0]}, Username: {user[1]}, Role: {user[2]}')

conn.close()
