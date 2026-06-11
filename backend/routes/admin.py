from flask import Blueprint, render_template, session, request, jsonify, redirect, url_for
from backend.models.models import get_recovery_progress, flag_patients_needing_intervention, add_surgery, get_surgeries, add_followup_visit, get_followup_visits
import sqlite3

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/recovery_progress/<int:patient_id>')
def recovery_progress(patient_id):
    logs = get_recovery_progress(patient_id)
    return render_template('recovery_progress.html', logs=logs, patient_id=patient_id)

@admin_bp.route('/flagged_patients')
def flagged_patients():
    flagged = flag_patients_needing_intervention()
    return render_template('flagged_patients.html', flagged=flagged)

@admin_bp.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    # Summary counts
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM RecoveryLog")
    total_logs = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Alert WHERE resolved = 0")
    unresolved_alerts = cursor.fetchone()[0]

    # Get users with their recovery log counts
    cursor.execute("""
        SELECT COALESCE(p.id, u.id) as patient_id, u.username, COUNT(r.id) as record_count
        FROM users u
        LEFT JOIN Patient p ON p.name = u.username
        LEFT JOIN RecoveryLog r ON COALESCE(p.id, u.id) = r.patient_id
        WHERE u.role = 'user' AND u.username NOT LIKE 'test_%' AND u.username NOT LIKE 'alert_%'
        GROUP BY patient_id, u.username
        ORDER BY u.username ASC
    """)
    users = cursor.fetchall()
    
    # Get recent recovery logs with correct column names
    cursor.execute("""
        SELECT r.id, r.patient_id, COALESCE(p.name, u.username) as patient_name, r.log_date, r.temperature, r.pain_level, r.symptoms, r.medication_taken
        FROM RecoveryLog r
        LEFT JOIN Patient p ON r.patient_id = p.id
        LEFT JOIN users u ON r.patient_id = u.id
        ORDER BY r.log_date DESC
        LIMIT 100
    """)
    logs = cursor.fetchall()

    # Get recent alerts
    cursor.execute("""
        SELECT a.id, a.patient_id, COALESCE(p.name, u.username) as patient_name, a.alert_date, a.alert_type, a.message, a.resolved
        FROM Alert a
        LEFT JOIN Patient p ON a.patient_id = p.id
        LEFT JOIN users u ON a.patient_id = u.id
        ORDER BY a.alert_date DESC
        LIMIT 200
    """)
    alerts = cursor.fetchall()

    # recent surgeries and follow-ups
    cursor.execute("SELECT s.id, s.patient_id, COALESCE(p.name, u.username) as patient_name, s.surgery_type, s.surgery_date, s.notes FROM Surgery s LEFT JOIN Patient p ON s.patient_id = p.id LEFT JOIN users u ON s.patient_id = u.id ORDER BY s.surgery_date DESC LIMIT 200")
    surgeries = cursor.fetchall()
    cursor.execute("SELECT f.id, f.patient_id, COALESCE(p.name, u.username) as patient_name, f.next_visit_date, f.doctor_notes FROM FollowUpVisit f LEFT JOIN Patient p ON f.patient_id = p.id LEFT JOIN users u ON f.patient_id = u.id ORDER BY f.next_visit_date DESC LIMIT 200")
    followups = cursor.fetchall()
    
    conn.close()
    return render_template('admin_dashboard.html', username=session.get('username'), users=users, logs=logs, alerts=alerts,
                           total_users=total_users, total_logs=total_logs, unresolved_alerts=unresolved_alerts,
                           surgeries=surgeries, followups=followups)



@admin_bp.route('/admin/patient_vitals/<int:patient_id>')
def patient_vitals(patient_id):
    if not session.get('username') or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    
    # Fetch all recovery logs for the patient
    cursor.execute("""
        SELECT id, log_date, temperature, blood_pressure, pain_level, symptoms, medication_taken, med_name, med_dosage, med_schedule, med_last_taken
        FROM RecoveryLog
        WHERE patient_id = ?
        ORDER BY log_date DESC
    """, (patient_id,))
    
    vitals = []
    for row in cursor.fetchall():
        vitals.append({
            'id': row[0],
            'log_date': row[1],
            'temperature': row[2],
            'blood_pressure': row[3],
            'pain_level': row[4],
            'symptoms': row[5],
            'medication_taken': row[6],
            'med_name': row[7],
            'med_dosage': row[8],
            'med_schedule': row[9],
            'med_last_taken': row[10]
        })
    
    conn.close()
    return jsonify({'patient_id': patient_id, 'vitals': vitals})


@admin_bp.route('/admin/resolve_alert/<int:alert_id>', methods=['POST'])
def resolve_alert(alert_id):
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE Alert SET resolved = 1 WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'alert_id': alert_id})


@admin_bp.route('/admin/delete_patient_records/<int:user_id>', methods=['POST'])
def delete_patient_records(user_id):
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    # Remove recovery logs for this patient (if any)
    cursor.execute("DELETE FROM RecoveryLog WHERE patient_id = ?", (user_id,))
    deleted_logs = cursor.rowcount
    # Optionally remove Patient record if exists
    cursor.execute("DELETE FROM Patient WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'user_id': user_id, 'deleted_logs': deleted_logs})


@admin_bp.route('/admin/add_surgery', methods=['POST'])
def admin_add_surgery():
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    patient_id = request.form.get('patient_id')
    surgery_type = request.form.get('surgery_type')
    surgery_date = request.form.get('surgery_date')
    notes = request.form.get('notes')
    try:
        add_surgery(patient_id, surgery_type, surgery_date, notes)
        return redirect(url_for('admin.admin_dashboard'))
    except Exception as e:
        return f"Failed to add surgery: {e}", 500


@admin_bp.route('/admin/add_followup', methods=['POST'])
def admin_add_followup():
    if not session.get('username') or session.get('role') != 'admin':
        return "Unauthorized: Admins only. Please log in as admin."
    patient_id = request.form.get('patient_id')
    next_visit_date = request.form.get('next_visit_date')
    doctor_notes = request.form.get('doctor_notes')
    try:
        add_followup_visit(patient_id, next_visit_date, doctor_notes)
        return redirect(url_for('admin.admin_dashboard'))
    except Exception as e:
        return f"Failed to add follow-up: {e}", 500

