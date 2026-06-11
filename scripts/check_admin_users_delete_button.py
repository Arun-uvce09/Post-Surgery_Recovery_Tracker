import requests

BASE='http://127.0.0.1:5000'
s = requests.Session()
print('Logging in admin...')
r = s.post(BASE+'/admin_login', data={'username':'admin','password':'admin123'})
print('Login status', r.status_code)
resp = s.get(BASE+'/admin/dashboard')
print('Dashboard status', resp.status_code)
# check for Delete button near users
text = resp.text
has_delete = 'Delete' in text and '/recovery_progress/' in text
print('Delete button present in users table?', has_delete)
