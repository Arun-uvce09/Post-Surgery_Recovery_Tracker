from backend.app import app


def run_test():
    with app.test_client() as c:
        with c.session_transaction() as sess:
            sess['role'] = 'admin'
            sess['username'] = 'admin'

        # GET the create form
        rv = c.get('/reports/patient/1/create')
        print('GET create form status:', rv.status_code)

        # POST a new report
        rv2 = c.post('/reports/patient/1/create', data={'title': 'Test report', 'content': 'This is a test.'}, follow_redirects=True)
        print('POST create status:', rv2.status_code)

        # List reports
        rv3 = c.get('/reports/patient/1/list')
        print('List status:', rv3.status_code)
        print('List length:', len(rv3.data) if rv3.data else 0)


if __name__ == '__main__':
    run_test()
