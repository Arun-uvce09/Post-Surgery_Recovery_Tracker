import requests

BASE='http://127.0.0.1:5000'
s = requests.Session()
print('Logging in admin...')
r = s.post(BASE+'/admin_login', data={'username':'admin','password':'admin123'})
print('Login status', r.status_code)
# add surgery
r2 = s.post(BASE+'/admin/add_surgery', data={'patient_id':'1','surgery_type':'TestOp','surgery_date':'2025-11-13','notes':'Test note'})
print('Add surgery status', r2.status_code)
# fetch admin dashboard
r3 = s.get(BASE+'/admin/dashboard')
print('Dashboard status', r3.status_code)
print('Contains TestOp?', 'TestOp' in r3.text)
