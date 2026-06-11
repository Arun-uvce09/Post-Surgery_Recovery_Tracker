import sqlite3
from datetime import date
from flask import Blueprint, render_template, session, abort, request, redirect, url_for, flash

from backend.models.models import create_patient_report, get_patient_reports

reports_bp = Blueprint('reports', __name__)


def _check_access(patient_id):
    role = session.get('role')
    username = session.get('username')
    if role == 'admin':
        return True
    if role == 'user':
        try:
            if int(username) == int(patient_id):
                return True
        except Exception:
            # try lookup by Patient.name
            try:
                conn = sqlite3.connect('recovery.db')
                cur = conn.cursor()
                cur.execute('SELECT id FROM Patient WHERE name = ?', (username,))
                r = cur.fetchone()
                conn.close()
                if r and r[0] == int(patient_id):
                    return True
            except Exception:
                return False
    return False


@reports_bp.route('/reports/patient/<int:patient_id>/create', methods=['GET', 'POST'])
def create_report(patient_id):
    if not _check_access(patient_id):
        abort(403)

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        created_by = session.get('username')
        if not content or not title:
            flash('Please provide a title and some content', 'warning')
            return render_template('report_patient_form.html', patient_id=patient_id, title=title, content=content)
        create_patient_report(patient_id, title, content, created_by)
        flash('Report saved', 'success')
        return redirect(url_for('reports.list_reports', patient_id=patient_id))

    return render_template('report_patient_form.html', patient_id=patient_id)


@reports_bp.route('/reports/patient/<int:patient_id>/list')
def list_reports(patient_id):
    if not _check_access(patient_id):
        abort(403)
    reports = get_patient_reports(patient_id)
    return render_template('report_patient_list.html', patient_id=patient_id, reports=reports)


@reports_bp.route('/reports/patient/<int:patient_id>/view/<int:report_id>')
def view_report(patient_id, report_id):
    if not _check_access(patient_id):
        abort(403)
    # fetch single report
    conn = sqlite3.connect('recovery.db')
    cur = conn.cursor()
    cur.execute('SELECT id, title, content, created_by, created_at FROM PatientReport WHERE id = ? AND patient_id = ?', (report_id, patient_id))
    r = cur.fetchone()
    conn.close()
    if not r:
        abort(404)
    return render_template('report_patient_view.html', report=r, patient_id=patient_id)
