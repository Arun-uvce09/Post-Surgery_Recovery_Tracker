from flask import Blueprint, request, jsonify, session
from backend.models.models import (
    create_chat_message,
    get_chats_for_patient,
    get_chats_between_users,
    get_all_chats,
)
import sqlite3


def resolve_session_user_id():
    """Try to resolve the logged-in user's numeric id.
    Logic:
    - If session['username'] is present, try to find users.id matching that username
    - Else if session['username'] is numeric, return int(session['username'])
    - Otherwise return None
    """
    uname = session.get('username')
    if not uname:
        return None
    # If uname looks like an integer (stored patient id), return it
    try:
        return int(uname)
    except Exception:
        pass
    # Otherwise try to look up in users table
    try:
        db = sqlite3.connect('recovery.db')
        cur = db.cursor()
        cur.execute('SELECT id FROM users WHERE username = ?', (uname,))
        row = cur.fetchone()
        db.close()
        if row:
            return row[0]
    except Exception:
        return None
    return None

chat_bp = Blueprint('chat', __name__, url_prefix='/chats')


@chat_bp.route('/', methods=['GET'])
def recent_chats():
    limit = int(request.args.get('limit', 200))
    rows = get_all_chats(limit=limit)
    keys = ['id', 'patient_id', 'sender_id', 'receiver_id', 'message', 'sent_at', 'is_read']
    data = [dict(zip(keys, r)) for r in rows]
    return jsonify({'chats': data})


@chat_bp.route('/patient/<int:patient_id>', methods=['GET'])
def chats_for_patient(patient_id):
    limit = int(request.args.get('limit', 200))
    # basic authorization: only admins or the patient themselves may fetch patient-scoped chats
    current_uid = resolve_session_user_id()
    role = session.get('role')
    # if user is logged in and role is 'user' then current_uid must match patient_id
    if role == 'user' and current_uid is not None and current_uid != patient_id:
        return jsonify({'error': 'forbidden'}), 403

    rows = get_chats_for_patient(patient_id, limit=limit)
    keys = ['id', 'patient_id', 'sender_id', 'receiver_id', 'message', 'sent_at', 'is_read']
    data = [dict(zip(keys, r)) for r in rows]
    return jsonify({'chats': data})


@chat_bp.route('/between/<int:user_a>/<int:user_b>', methods=['GET'])
def chats_between(user_a, user_b):
    limit = int(request.args.get('limit', 200))
    rows = get_chats_between_users(user_a, user_b, limit=limit)
    keys = ['id', 'patient_id', 'sender_id', 'receiver_id', 'message', 'sent_at', 'is_read']
    data = [dict(zip(keys, r)) for r in rows]
    return jsonify({'chats': data})


@chat_bp.route('/send', methods=['POST'])
def send_message():
    payload = request.get_json() or {}
    # Require logged-in user as sender for security
    sess_uid = resolve_session_user_id()
    if sess_uid is None:
        return jsonify({'error': 'authentication required'}), 401

    receiver_id = payload.get('receiver_id')
    message = payload.get('message')
    patient_id = payload.get('patient_id')

    if not receiver_id or not message:
        return jsonify({'error': 'receiver_id and message are required'}), 400

    # validate receiver exists
    try:
        db = sqlite3.connect('recovery.db')
        cur = db.cursor()
        cur.execute('SELECT id FROM users WHERE id = ?', (receiver_id,))
        if not cur.fetchone():
            db.close()
            return jsonify({'error': 'receiver not found'}), 404
        db.close()
    except Exception:
        return jsonify({'error': 'internal error validating receiver'}), 500

    rowid = create_chat_message(sess_uid, receiver_id, message, patient_id=patient_id)
    return jsonify({'status': 'ok', 'id': rowid})


@chat_bp.route('/mark_read', methods=['POST'])
def mark_read():
    payload = request.get_json() or {}
    ids = payload.get('chat_ids')
    if not ids or not isinstance(ids, list):
        return jsonify({'error': 'chat_ids must be a list of ids'}), 400
    # Only allow marking as read by the message receiver or admin
    sess_uid = resolve_session_user_id()
    if sess_uid is None and session.get('role') != 'admin':
        return jsonify({'error': 'authentication required'}), 401

    db = sqlite3.connect('recovery.db')
    cur = db.cursor()
    placeholders = ','.join(['?'] * len(ids))
    if session.get('role') == 'admin':
        cur.execute(f"UPDATE Chat SET is_read = 1 WHERE id IN ({placeholders})", tuple(ids))
    else:
        # only update rows where receiver_id matches sess_uid
        cur.execute(f"UPDATE Chat SET is_read = 1 WHERE id IN ({placeholders}) AND receiver_id = ?", tuple(ids + [sess_uid]))
    db.commit()
    changed = cur.rowcount
    db.close()
    return jsonify({'updated': changed})
