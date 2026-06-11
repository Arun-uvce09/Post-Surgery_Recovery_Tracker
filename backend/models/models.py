import sqlite3
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()


def get_recovery_progress(patient_id):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT log_date, temperature, pain_level, symptoms, medication_taken
        FROM RecoveryLog
        WHERE patient_id = ?
        ORDER BY log_date ASC
    ''', (patient_id,))
    logs = cursor.fetchall()
    conn.close()
    return logs

def flag_patients_needing_intervention():
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT patient_id, COUNT(*) as alert_count
        FROM Alert
        WHERE resolved = 0
        GROUP BY patient_id
        HAVING alert_count > 2
    ''')
    flagged = cursor.fetchall()
    conn.close()
    return flagged
def init_recovery_db():
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.executescript('''
    CREATE TABLE IF NOT EXISTS Patient (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        dob DATE,
        contact TEXT
    );
    CREATE TABLE IF NOT EXISTS Surgery (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        surgery_type TEXT,
        surgery_date DATE,
        notes TEXT,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS Medication (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        medication_name TEXT,
        dosage TEXT,
        start_date DATE,
        end_date DATE,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS RecoveryLog (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        log_date DATE,
        temperature REAL,
        pain_level INTEGER,
        symptoms TEXT,
        medication_taken INTEGER,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS FollowUpVisit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        next_visit_date DATE,
        doctor_notes TEXT,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS Alert (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        alert_date DATE,
        alert_type TEXT,
        message TEXT,
        resolved INTEGER DEFAULT 0,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS Chat (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        sender_id INTEGER,
        receiver_id INTEGER,
        message TEXT,
        sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        is_read INTEGER DEFAULT 0,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    CREATE TABLE IF NOT EXISTS PatientReport (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        title TEXT,
        content TEXT,
        created_by TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(patient_id) REFERENCES Patient(id)
    );
    DROP TRIGGER IF EXISTS trigger_alert_on_recoverylog;
    CREATE TRIGGER trigger_alert_on_recoverylog
    AFTER INSERT ON RecoveryLog
    BEGIN
        -- Create an alert for abnormal temperature
        INSERT INTO Alert (patient_id, alert_date, alert_type, message)
        SELECT NEW.patient_id, NEW.log_date, 'Abnormal Vitals', 'Temperature abnormal: ' || NEW.temperature
        WHERE NEW.temperature > 38.0 OR NEW.temperature < 36.0;

        -- Create an alert for very high pain levels
        INSERT INTO Alert (patient_id, alert_date, alert_type, message)
        SELECT NEW.patient_id, NEW.log_date, 'Abnormal Vitals', 'High pain level reported: ' || NEW.pain_level || '/10'
        WHERE NEW.pain_level IS NOT NULL AND NEW.pain_level > 7;
    END;
    ''')
    conn.commit()
    conn.close()
    # Post-creation: ensure new columns exist for older DBs
    try:
        _ensure_column_exists('Surgery', 'notes', 'TEXT')
        _ensure_column_exists('FollowUpVisit', 'next_visit_date', 'DATE')
        _ensure_column_exists('FollowUpVisit', 'doctor_notes', 'TEXT')
    except Exception:
        # If migration fails, ignore to avoid crashing startup
        pass

def init_db():
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    ''')
    conn.commit()
    conn.close()

def create_user(username, password, role):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
    cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (username, hashed_pw, role))
    conn.commit()
    conn.close()


def create_chat_message(sender_id, receiver_id, message, patient_id=None):
    """Insert a chat message. patient_id optional (for patient-centered chats). Returns inserted row id."""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Chat (patient_id, sender_id, receiver_id, message) VALUES (?, ?, ?, ?)",
        (patient_id, sender_id, receiver_id, message),
    )
    conn.commit()
    rowid = cursor.lastrowid
    conn.close()
    return rowid


def _ensure_column_exists(table, column_name, column_def):
    """Ensure a column exists on an existing table; add it if missing."""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cursor.fetchall()]
    if column_name not in cols:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column_name} {column_def}")
        conn.commit()
    conn.close()


def add_surgery(patient_id, surgery_type, surgery_date, notes=None):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Surgery (patient_id, surgery_type, surgery_date, notes) VALUES (?, ?, ?, ?)",
        (patient_id, surgery_type, surgery_date, notes),
    )
    conn.commit()
    rowid = cursor.lastrowid
    conn.close()
    return rowid


def get_surgeries(patient_id, limit=100):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, patient_id, surgery_type, surgery_date, notes FROM Surgery WHERE patient_id = ? ORDER BY surgery_date DESC LIMIT ?",
        (patient_id, limit),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def add_followup_visit(patient_id, next_visit_date, doctor_notes=None):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO FollowUpVisit (patient_id, next_visit_date, doctor_notes) VALUES (?, ?, ?)",
        (patient_id, next_visit_date, doctor_notes),
    )
    conn.commit()
    rowid = cursor.lastrowid
    conn.close()
    return rowid


def get_followup_visits(patient_id, limit=50):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, patient_id, next_visit_date, doctor_notes FROM FollowUpVisit WHERE patient_id = ? ORDER BY next_visit_date DESC LIMIT ?",
        (patient_id, limit),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_chats_for_patient(patient_id, limit=200):
    """Return messages for a given patient ordered by sent_at asc."""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, patient_id, sender_id, receiver_id, message, sent_at, is_read FROM Chat WHERE patient_id = ? ORDER BY sent_at ASC LIMIT ?",
        (patient_id, limit),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_chats_between_users(user_a, user_b, limit=200):
    """Return messages between two users (either direction) ordered by sent_at asc."""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, patient_id, sender_id, receiver_id, message, sent_at, is_read
        FROM Chat
        WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
        ORDER BY sent_at ASC
        LIMIT ?
        """,
        (user_a, user_b, user_b, user_a, limit),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_all_chats(limit=500):
    """Return recent chats across the system ordered by sent_at desc."""
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, patient_id, sender_id, receiver_id, message, sent_at, is_read FROM Chat ORDER BY sent_at DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def create_patient_report(patient_id, title, content, created_by=None):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO PatientReport (patient_id, title, content, created_by) VALUES (?, ?, ?, ?)",
        (patient_id, title, content, created_by),
    )
    conn.commit()
    rowid = cursor.lastrowid
    conn.close()
    return rowid


def get_patient_reports(patient_id, limit=50):
    conn = sqlite3.connect('recovery.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, content, created_by, created_at FROM PatientReport WHERE patient_id = ? ORDER BY created_at DESC LIMIT ?",
        (patient_id, limit),
    )
    rows = cursor.fetchall()
    conn.close()
    return rows
