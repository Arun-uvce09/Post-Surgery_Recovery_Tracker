import sys
import traceback

try:
    print("Importing Flask...")
    from flask import Flask
    print("[OK] Flask imported")
    
    print("Importing models...")
    from backend.models.models import init_db, init_recovery_db
    print("[OK] Models imported")
    
    print("Importing auth routes...")
    from backend.routes.auth import auth_bp
    print("[OK] Auth routes imported")
    
    print("Importing admin routes...")
    from backend.routes.admin import admin_bp
    print("[OK] Admin routes imported")
    
    print("Importing user routes...")
    from backend.routes.user import user_bp
    print("[OK] User routes imported")
    
    print("Importing chat routes...")
    from backend.routes.chat import chat_bp
    print("[OK] Chat routes imported")
    
    print("Importing reports routes...")
    from backend.routes.reports import reports_bp
    print("[OK] Reports routes imported")
    
    print("Importing app...")
    from backend.app import app
    print("[OK] App imported successfully!")
    
    print("\n" + "="*60)
    print("SUCCESS! FLASK APP IS RUNNING")
    print("="*60)
    print("Open your browser to: http://127.0.0.1:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000, use_reloader=False)
    
except Exception as e:
    print(f"\n[ERROR] {str(e)}")
    traceback.print_exc()
    sys.exit(1)
