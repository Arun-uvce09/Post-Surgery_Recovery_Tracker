import requests

BASE='http://127.0.0.1:5000'
s = requests.Session()
print('Logging in admin...')
r = s.post(BASE+'/admin_login', data={'username':'admin','password':'admin123'})
print('Login status', r.status_code)
resp = s.get(BASE+'/admin/dashboard')
html = resp.text
# find patient users table region
start = html.find('<div class="card">')
# crude check: count occurrences of 'data-patient-id' rows and whether 'admin' appears inside that table block
users_block = ''
if 'Patient Users' in html:
    pu_index = html.find('Patient Users')
    # take substring after this occurrence
    users_block = html[pu_index:pu_index+2000]

print('Patient Users block snippet:')
print(users_block[:800])

contains_admin = 'admin' in users_block.lower()
print('\nDoes patient users block contain "admin"? ->', contains_admin)
