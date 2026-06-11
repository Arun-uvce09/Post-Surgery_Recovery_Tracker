from backend.app import app

def run_test():
    with app.test_client() as c:
        # simulate a logged-in user with patient id 1
        with c.session_transaction() as sess:
            sess['role'] = 'user'
            sess['username'] = '1'
        rv = c.get('/user/dashboard')
        print('Status:', rv.status_code)
        # ensure the page contains the JS variable with patient id
        ok = b'CURRENT_USER_ID = 1' in rv.data
        print('Contains patient id JS variable:', ok)
        if not ok:
            print(rv.data.decode('utf-8')[:2000])

if __name__ == '__main__':
    run_test()
