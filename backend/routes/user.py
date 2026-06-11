from flask import Blueprint, render_template, session, request, flash, redirect, url_for
import sqlite3
from datetime import date
from backend.models.models import create_chat_message, add_followup_visit, get_surgeries, get_followup_visits

user_bp = Blueprint('user', __name__)

@user_bp.route('/user/dashboard')
def user_dashboard():
    if not session.get('username') or session.get('role') != 'user':
        return "Unauthorized: Users only. Please log in as user."
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    # Prefer numeric patient_id in session; fallback to username if necessary
    patient_id = session.get('patient_id') or session.get('username')
    cursor.execute("SELECT log_date, temperature, blood_pressure, pain_level, symptoms, medication_taken FROM RecoveryLog WHERE patient_id = ? ORDER BY log_date ASC", (patient_id,))
    logs = cursor.fetchall()
    # fetch surgeries and followups for this patient
    surgeries = get_surgeries(patient_id)
    followups = get_followup_visits(patient_id)
    # Fetch available admins to allow sending alerts to a specific admin
    cursor.execute("SELECT id, username FROM users WHERE role = 'admin'")
    admins = cursor.fetchall()
    conn.close()
    return render_template('user_dashboard.html', username=session.get('username'), logs=logs, admins=admins, surgeries=surgeries, followups=followups)


@user_bp.route('/submit_vitals', methods=['POST'])
def submit_vitals():
    if not session.get('username') or session.get('role') != 'user':
        return "Unauthorized: Users only. Please log in as user."

    patient_id = session.get('patient_id') or session.get('username')
    date = request.form.get('date')
    temperature = request.form.get('temperature')
    blood_pressure = request.form.get('blood_pressure')
    pain_level = request.form.get('pain_level')
    symptoms = request.form.get('symptoms')
    medication_taken = request.form.get('medication_taken')
    medication_name = request.form.get('medication_name')
    medication_dose = request.form.get('medication_dose')
    medication_freq = request.form.get('medication_freq')

    # Normalize values
    try:
        temp_val = float(temperature) if temperature else None
    except ValueError:
        temp_val = None

    try:
        pain_val = int(pain_level) if pain_level is not None and pain_level != '' else None
    except ValueError:
        pain_val = None

    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO RecoveryLog (patient_id, log_date, temperature, blood_pressure, pain_level, symptoms, medication_taken, med_name, med_dosage, med_schedule)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (patient_id, date, temp_val, blood_pressure, pain_val, symptoms, 1 if medication_taken else 0, medication_name, medication_dose, medication_freq)
    )
    conn.commit()
    conn.close()

    # Generate alerts based on vitals
    alerts = []
    if temp_val is not None:
        if temp_val >= 38.0:
            alerts.append(f"High temperature detected: {temp_val}°C — seek attention if persists.")
        elif temp_val < 35.0:
            alerts.append(f"Low temperature detected: {temp_val}°C — check for hypothermia.")

    if pain_val is not None and pain_val >= 8:
        alerts.append(f"High pain level reported: {pain_val}/10 — consider contacting your provider.")

    if alerts:
        for a in alerts:
            flash(a, 'danger')
    else:
        flash('Vitals saved successfully.', 'success')

    return redirect(url_for('user.user_dashboard'))


@user_bp.route('/send_alert', methods=['POST'])
def send_alert():
    if not session.get('username') or session.get('role') != 'user':
        return "Unauthorized: Users only. Please log in as user."

    patient_id = session.get('patient_id') or session.get('username')
    alert_type = request.form.get('alert_type') or 'General'
    issue = request.form.get('issue') or ''
    admin_id = request.form.get('admin_id')

    # Insert into Alert table
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    try:
        alert_date = date.today().isoformat()
        cursor.execute(
            "INSERT INTO Alert (patient_id, alert_date, alert_type, message, resolved) VALUES (?, ?, ?, ?, 0)",
            (patient_id, alert_date, alert_type, issue)
        )
        conn.commit()
        # Optionally notify the admin via Chat
        try:
            if admin_id:
                create_chat_message(sender_id=patient_id, receiver_id=int(admin_id), message=f"ALERT ({alert_type}): {issue}", patient_id=patient_id)
        except Exception:
            # don't block if chat creation fails
            pass
        flash('Emergency alert sent to admin.', 'danger')
    except Exception as e:
        flash(f'Failed to send alert: {e}', 'danger')
    finally:
        conn.close()

    return redirect(url_for('user.user_dashboard'))


@user_bp.route('/user/add_followup', methods=['POST'])
def user_add_followup():
    if not session.get('username') or session.get('role') != 'user':
        return "Unauthorized: Users only. Please log in as user."
    patient_id = session.get('patient_id') or session.get('username')
    next_visit_date = request.form.get('next_visit_date')
    notes = request.form.get('notes')
    try:
        add_followup_visit(patient_id, next_visit_date, doctor_notes=notes)
        flash('Follow-up request created.', 'success')
    except Exception as e:
        flash(f'Failed to create follow-up: {e}', 'danger')
    return redirect(url_for('user.user_dashboard'))

@user_bp.route('/upload', methods=['GET', 'POST'])
def upload():
    error = None
    if request.method == 'POST':
        # Accept files from form field named either 'report' or 'file'
        upload_field = None
        if 'report' in request.files and request.files['report'].filename:
            upload_field = 'report'
        elif 'file' in request.files and request.files['file'].filename:
            upload_field = 'file'

        if not upload_field:
            error = "No file selected. Please choose a file to upload."
        else:
            from backend.app import docs
            try:
                uploaded_file = request.files[upload_field]
                # Prefer configured storage (docs.save) if available
                try:
                    filename = docs.save(uploaded_file)
                    return f"Uploaded: {filename}"
                except Exception:
                    # Fallback: save to frontend/static/uploads locally
                    import os
                    from werkzeug.utils import secure_filename
                    uploads_dir = os.path.join(os.getcwd(), 'frontend', 'static', 'uploads')
                    os.makedirs(uploads_dir, exist_ok=True)
                    filename = secure_filename(uploaded_file.filename)
                    save_path = os.path.join(uploads_dir, filename)
                    uploaded_file.save(save_path)
                    return f"Uploaded (local): {filename}"
            except Exception as e:
                error = f"Upload failed: {str(e)}"
    # Simple GET form (kept for quick testing) - field name 'file' matches dashboard
    return '''
        <form method="POST" enctype="multipart/form-data">
            <input type="file" name="file">
            <input type="submit">
        </form>
        <div style="color:red;">{}</div>
    '''.format(error if error else '')

@user_bp.route('/chart')
def chart():
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute("SELECT LogDate, Temperature FROM RecoveryLog WHERE PatientID = ?", (1,))
    data = cursor.fetchall()
    conn.close()

    dates = [row[0] for row in data]
    temps = [row[1] for row in data]

    plt.plot(dates, temps, marker='o')
    plt.title('Recovery Temperature Over Time')
    plt.xlabel('Date')
    plt.ylabel('Temperature')
    plt.savefig('frontend/static/images/recovery_chart.png')
    plt.close()

    return '<img src="/static/images/recovery_chart.png">'

