import requests

BASE='http://127.0.0.1:5000'
s = requests.Session()
print('Logging in admin...')
r = s.post(BASE+'/admin_login', data={'username':'admin','password':'admin123'})
print('Login status', r.status_code)
# fetch initial dashboard and find total logs
r0 = s.get(BASE+'/admin/dashboard')
text = r0.text
import re
m = re.search(r'Total Logs</div>\s*<div class="h4 mb-0">\s*(\d+)', text)
initial_total = int(m.group(1)) if m else None
print('Initial total logs:', initial_total)
# pick a patient id from users list
m2 = re.search(r'/recovery_progress/(\d+)', text)
if not m2:
    print('No patient id found on dashboard')
    exit(0)
pid = int(m2.group(1))
print('Using patient id', pid)
# call delete endpoint
r1 = s.post(f'{BASE}/admin/delete_patient_records/{pid}')
print('Delete response', r1.status_code, r1.text)
# fetch dashboard again
r2 = s.get(BASE+'/admin/dashboard')
text2 = r2.text
m3 = re.search(r'Total Logs</div>\s*<div class="h4 mb-0">\s*(\d+)', text2)
new_total = int(m3.group(1)) if m3 else None
print('New total logs:', new_total)
print('Delta:', (initial_total, new_total, initial_total - new_total if initial_total is not None and new_total is not None else 'n/a'))
