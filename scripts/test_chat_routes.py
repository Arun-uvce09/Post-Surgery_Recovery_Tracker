#!/usr/bin/env python3
"""Quick smoke test for chat routes using Flask test_client."""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app import app


def pretty_print(resp):
    print('Status:', resp.status_code)
    try:
        print('JSON:', resp.get_json())
    except Exception:
        print('Data:', resp.data)


if __name__ == '__main__':
    client = app.test_client()
    # Set a session to simulate logged-in user (id 1)
    with client.session_transaction() as sess:
        sess['username'] = 1
        sess['role'] = 'user'

    # Send a message (session will be used as sender)
    payload = {'receiver_id': 2, 'message': 'Hello from test script'}
    print('\nPOST /chats/send')
    r = client.post('/chats/send', json=payload)
    pretty_print(r)

    # Get recent chats
    print('\nGET /chats')
    r = client.get('/chats')
    pretty_print(r)

    # Get chats between users 1 and 2
    print('\nGET /chats/between/1/2')
    r = client.get('/chats/between/1/2')
    pretty_print(r)

    # Mark the last message read if we have an id
    js = r.get_json() or {}
    chats = js.get('chats') or []
    if chats:
        last_id = chats[-1]['id']
        print('\nPOST /chats/mark_read')
        r2 = client.post('/chats/mark_read', json={'chat_ids': [last_id]})
        pretty_print(r2)

    # Create a patient-scoped message
    print('\nPOST /chats/send (patient_id=1)')
    r = client.post('/chats/send', json={'sender_id': 2, 'receiver_id': 1, 'message': 'Patient message', 'patient_id': 1})
    pretty_print(r)

    print('\nGET /chats/patient/1')
    r = client.get('/chats/patient/1')
    pretty_print(r)
