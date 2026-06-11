# Post-recovery (local dev)

This is a small Flask app for tracking recovery and chat between patients and staff.

Quick start (Windows PowerShell):

1) Create and activate a Python venv (if not already created):

```powershell
python -m venv venv; .\venv\Scripts\Activate.ps1
```

2) Install requirements:

```powershell
pip install -r requirements.txt
```

3) Initialize the database (creates tables if missing):

```powershell
.\venv\Scripts\python.exe scripts\run_init_recovery_db.py
```

4) Run the app:

```powershell
.\venv\Scripts\python.exe run.py
```

5) Open the app in your browser at http://127.0.0.1:5000

Development notes:
- Chat endpoints are available under `/chats`.
- Admin chat viewer is at `/admin/chats` (requires admin login).
- The repository contains simple smoke tests under `scripts/test_chat_routes.py`.

If you want, I can (a) add a simple registration/login flow to create users, (b) enable WebSockets for real-time chat, or (c) further style the UI.

Polish and styling added in this update:
- Bootstrap layout and navbar (base template)
- Font Awesome icons for UI affordances
- Chat bubbles (incoming/outgoing), timestamp formatting, and unread badge

To run the smoke tests after changes:

```powershell
.\venv\Scripts\python.exe scripts\test_chat_routes.py
```
