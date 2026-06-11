#!/usr/bin/env python
"""Fix the admin.py file by removing duplicate blueprint and consolidating routes"""

admin_py_content = '''from flask import Blueprint, render_template, session, redirect, url_for, flash, request, jsonify
from backend.models.models import get_recovery_progress, flag_patients_needing_intervention, get_all_chats
import sqlite3

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/recovery_progress/<int:patient_id>')
def recovery_progress(patient_id):
    logs = get_recovery_progress(patient_id)
    return render_template('recovery_progress.html', logs=logs, patient_id=patient_id)

@admin_bp.route('/flagged_patients')
def flagged_patients():
    if not session.get('username') or session.get('role') != 'admin':
        flash('Unauthorized. Admin access required.', 'danger')
        return redirect(url_for('auth.admin_login'))
    
    flagged = flag_patients_needing_intervention()
    return render_template('flagged_patients.html', flagged=flagged)

@admin_bp.route('/admin/staff_directory')
def staff_directory():
    if not session.get('username') or session.get('role') != 'admin':
        flash('Unauthorized. Admin access required.', 'danger')
        return redirect(url_for('auth.admin_login'))
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        # Get all admin and staff users
        cursor.execute('SELECT id, username, role FROM users WHERE role IN (?, ?)', ('admin', 'staff'))
        staff = cursor.fetchall()
        conn.close()
        
        return render_template('staff_directory.html', staff=staff)
    except Exception as e:
        flash(f'Error loading staff directory: {str(e)}', 'danger')
        return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/get_patient_alerts/<int:patient_id>', methods=['GET'])
def get_patient_alerts(patient_id):
    if not session.get('username') or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        cursor.execute(\'\'\'
            SELECT id, alert_type, message, alert_date, created_at, resolved
            FROM Alert
            WHERE patient_id = ?
            ORDER BY created_at DESC
        \'\'\', (patient_id,))
        
        alerts = cursor.fetchall()
        conn.close()
        
        alerts_list = [
            {
                'id': alert[0],
                'alert_type': alert[1],
                'message': alert[2],
                'alert_date': alert[3],
                'created_at': alert[4],
                'resolved': bool(alert[5])
            }
            for alert in alerts
        ]
        
        return jsonify({'alerts': alerts_list}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/resolve_alerts/<int:patient_id>', methods=['POST'])
def resolve_alerts(patient_id):
    if not session.get('username') or session.get('role') != 'admin':
        flash('Unauthorized. Admin access required.', 'danger')
        return redirect(url_for('auth.admin_login'))
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE Alert SET resolved = 1 WHERE patient_id = ?', (patient_id,))
        conn.commit()
        # get patient name for message
        cursor.execute('SELECT name FROM Patient WHERE id = ?', (patient_id,))
        p = cursor.fetchone()
        pname = p[0] if p else str(patient_id)
        flash(f'All alerts for {pname} have been marked resolved.', 'success')
    except Exception as e:
        flash(f'Error resolving alerts: {str(e)}', 'danger')
    finally:
        conn.close()
    return redirect(url_for('admin.flagged_patients'))

@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    # Get users with their patient records count
    cursor.execute("""
        SELECT u.id, u.username, u.role, COUNT(r.id) as record_count 
        FROM users u 
        LEFT JOIN Patient p ON u.username = p.name 
        LEFT JOIN RecoveryLog r ON p.id = r.patient_id
        WHERE u.role = 'user'
        GROUP BY u.id
    """)
    users = cursor.fetchall()
    
    # Get recent logs for all patients
    cursor.execute("""
        SELECT r.id, p.name, r.log_date, r.temperature, r.symptoms
        FROM RecoveryLog r
        JOIN Patient p ON r.patient_id = p.id
        ORDER BY r.log_date DESC
        LIMIT 10
    """)
    logs = cursor.fetchall()
    conn.close()
    return render_template('admin_dashboard.html', username=session.get('username'), users=users, logs=logs)

@admin_bp.route('/admin/delete_patient_records/<int:patient_id>', methods=['POST'])
def delete_patient_records(patient_id):
    if not session.get('username') or session.get('role') != 'admin':
        flash('Unauthorized. Admin access required.', 'danger')
        return redirect(url_for('auth.admin_login'))
        
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        # Get patient name for confirmation message
        cursor.execute("SELECT name FROM Patient WHERE id = ?", (patient_id,))
        patient = cursor.fetchone()
        
        if patient:
            # Delete records from RecoveryLog
            cursor.execute("DELETE FROM RecoveryLog WHERE patient_id = ?", (patient_id,))
            # Delete from Patient table (this will fail if there are other foreign key constraints)
            cursor.execute("DELETE FROM Patient WHERE id = ?", (patient_id,))
            conn.commit()
            flash(f'Successfully deleted all records for patient {patient[0]}', 'success')
        else:
            flash('Patient not found', 'warning')
            
    except Exception as e:
        flash(f'Error deleting records: {str(e)}', 'danger')
    finally:
        conn.close()
    
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/delete_all_records', methods=['POST'])
def delete_all_records():
    if not session.get('username') or session.get('role') != 'admin':
        flash('Unauthorized. Admin access required.', 'danger')
        return redirect(url_for('auth.admin_login'))
    
    try:
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        
        # Delete all recovery logs
        cursor.execute("DELETE FROM RecoveryLog")
        # Delete all patient records
        cursor.execute("DELETE FROM Patient")
        
        conn.commit()
        flash('Successfully deleted all patient records', 'success')
        
    except Exception as e:
        flash(f'Error deleting records: {str(e)}', 'danger')
    finally:
        conn.close()
    
    return redirect(url_for('admin.admin_dashboard'))


@admin_bp.route('/admin/chats')
def admin_chats():
    if not session.get('username') or session.get('role') != 'admin':
        return redirect(url_for('auth.login'))
    chats = get_all_chats(limit=500)
    return render_template('admin_chats.html', chats=chats)
'''

# Write the fixed file
with open('backend/routes/admin.py', 'w') as f:
    f.write(admin_py_content)

print("✓ admin.py has been rebuilt with all routes properly consolidated")
print("✓ Removed duplicate admin_bp definition")
print("✓ All routes are now correctly registered")
