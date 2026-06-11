
from flask import Blueprint, render_template, request, redirect, session, flash
from flask_bcrypt import Bcrypt
from backend.models.models import create_user
from backend.routes.forms import RegisterForm
import sqlite3

auth_bp = Blueprint('auth', __name__)
bcrypt = Bcrypt()

@auth_bp.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        cursor.execute("SELECT password, role FROM users WHERE username=?", (username,))
        result = cursor.fetchone()
        conn.close()
        if result and result[1] == 'admin' and bcrypt.check_password_hash(result[0], password):
            session['username'] = username
            session['role'] = result[1]
            return redirect('/admin/dashboard')
        else:
            error = "Invalid admin credentials. Please try again."
    return render_template('admin_login.html', error=error)

@auth_bp.route('/user_register', methods=['GET', 'POST'])
def user_register():
    form = RegisterForm()
    error = None
    if form.validate_on_submit():
        # Force role to 'user' for the user registration page regardless of submitted role
        try:
            create_user(form.username.data, form.password.data, 'user')

            # Ensure a Patient row exists for this username (create if missing)
            conn = sqlite3.connect('recovery.db')
            cur = conn.cursor()
            cur.execute('SELECT id FROM Patient WHERE name = ?', (form.username.data,))
            r = cur.fetchone()
            if r:
                patient_id = r[0]
            else:
                cur.execute('INSERT INTO Patient (name) VALUES (?)', (form.username.data,))
                patient_id = cur.lastrowid
                conn.commit()
            conn.close()

            flash('Registration successful! Please log in.', 'success')
            # Optionally you could sign the user in immediately and set session:
            # session['username'] = form.username.data
            # session['role'] = 'user'
            # session['patient_id'] = patient_id

            return redirect('/user_login')
        except Exception as e:
            error = str(e)
    return render_template('user_register.html', form=form, error=error)

@auth_bp.route('/user_login', methods=['GET', 'POST'])
def user_login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        cursor.execute("SELECT password, role FROM users WHERE username=?", (username,))
        result = cursor.fetchone()
        
        if result and result[1] == 'user' and bcrypt.check_password_hash(result[0], password):
            # Get or create patient record
            cursor.execute('SELECT id FROM Patient WHERE name = ?', (username,))
            patient = cursor.fetchone()
            if patient:
                patient_id = patient[0]
            else:
                cursor.execute('INSERT INTO Patient (name) VALUES (?)', (username,))
                patient_id = cursor.lastrowid
                conn.commit()
            
            session['username'] = username
            session['role'] = result[1]
            session['patient_id'] = patient_id
            conn.close()
            return redirect('/user/dashboard')
        else:
            conn.close()
            error = "Invalid user credentials. Please try again."
    return render_template('user_login.html', error=error)

@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@auth_bp.route('/')
def main():
    return render_template('main.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = sqlite3.connect('recovery.db')
        cursor = conn.cursor()
        cursor.execute("SELECT password, role FROM users WHERE username=?", (username,))
        result = cursor.fetchone()
        conn.close()
        if result and result[1] == 'admin' and bcrypt.check_password_hash(result[0], password):
            session['username'] = username
            session['role'] = result[1]
            return redirect(f"/{result[1]}/dashboard")
        else:
            error = "Invalid admin credentials. Please try again."
    return render_template('login.html', error=error)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        create_user(form.username.data, form.password.data, form.role.data)
        return redirect('/login')
    return render_template('register.html', form=form)
