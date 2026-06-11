import requests

BASE='http://127.0.0.1:5000'
s = requests.Session()
# login as admin
r = s.post(BASE + '/admin_login', data={'username':'admin','password':'admin123'}, allow_redirects=True)
print('Login status', r.status_code)
# now logout
r2 = s.get(BASE + '/logout', allow_redirects=True)
print('After logout, final URL:', r2.url)
print('Final status code:', r2.status_code)
# show if the returned page contains main content like 'Welcome' or main-specific text
print('Contains home content snippet:', 'Welcome' in r2.text or 'main' in r2.text.lower())
