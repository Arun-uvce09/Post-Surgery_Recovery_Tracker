#!/usr/bin/env python3
"""Safe migration: add missing columns (non-destructive) to recovery.db.

Run from project root (script uses relative path to recovery.db).
"""
import sqlite3
import os
import sys


def get_db_path():
    # recovery.db is expected in the project root (one level up from scripts/)
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    return os.path.join(base, 'recovery.db')


def table_columns(conn, table):
    cur = conn.execute(f"PRAGMA table_info('{table}')")
    return {row[1] for row in cur.fetchall()}  # set of column names


def add_column_if_missing(conn, table, column_def):
    # column_def: full `name TYPE [DEFAULT ...]` string used for ALTER TABLE ADD COLUMN
    col_name = column_def.split()[0]
    existing = table_columns(conn, table)
    if col_name in existing:
        print(f"[SKIP] {table}.{col_name} already exists")
        return False
    sql = f"ALTER TABLE {table} ADD COLUMN {column_def}"
    print(f"[ADD] Executing: {sql}")
    conn.execute(sql)
    return True


def main():
    db = get_db_path()
    if not os.path.exists(db):
        print(f"Database not found at {db}")
        sys.exit(1)

    conn = sqlite3.connect(db)
    conn.execute('PRAGMA foreign_keys = ON')

    # Map of table -> list of column definitions to ensure exist
    additions = {
        'Surgery': ['notes TEXT'],
        'RecoveryLog': ['blood_pressure TEXT'],
        'Medication': ['schedule TEXT', 'last_taken DATETIME'],
        'FollowUpVisit': ['doctor_notes TEXT'],
        'Alert': ['created_at DATETIME']
    }

    changed = False
    for table, cols in additions.items():
        # Ensure table exists first
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
        if not cur.fetchone():
            print(f"[WARN] Table {table} does not exist in DB; skipping additions for it")
            continue
        for col in cols:
            try:
                if add_column_if_missing(conn, table, col):
                    changed = True
            except sqlite3.OperationalError as e:
                print(f"[ERROR] Could not add column {col} to {table}: {e}")

    if changed:
        conn.commit()
        print("Migration complete: some columns were added.")
    else:
        print("No changes made. All target columns already exist.")

    conn.close()


if __name__ == '__main__':
    main()
"""
Migration script to add missing columns to recovery.db safely (non-destructive).
Run with the project's virtualenv Python: venv\Scripts\python.exe scripts\migrate_add_columns.py
"""
import sqlite3
import sys

DB_PATH = 'recovery.db'

# Map of table -> list of (column_name, column_def_sql)
ADDITIONS = {
    'Surgery': [
        ("notes", "TEXT")
    ],
    'Medication': [
        ("schedule", "TEXT"),
        ("last_taken", "DATETIME")
    ],
    'RecoveryLog': [
        ("blood_pressure", "TEXT"),
    ],
    'FollowUpVisit': [
        ("doctor_notes", "TEXT"),
    ],
    'Alert': [
        ("created_at", "DATETIME")
    ]
}


def table_columns(conn, table):
    cur = conn.cursor()
    cur.execute("PRAGMA table_info('%s')" % table)
    return [row[1] for row in cur.fetchall()]


def add_column(conn, table, col_def):
    col_name, col_sql = col_def
    sql = f"ALTER TABLE {table} ADD COLUMN {col_name} {col_sql}"
    print(f"Executing: {sql}")
    conn.execute(sql)


def main():
    conn = sqlite3.connect(DB_PATH)
    try:
        for table, cols in ADDITIONS.items():
            existing = table_columns(conn, table)
            if not existing:
                print(f"Table {table} does not exist; skipping additions for it.")
                continue
            for col in cols:
                if col[0] in existing:
                    print(f"Column {col[0]} already exists in {table}; skipping.")
                else:
                    add_column(conn, table, col)
        conn.commit()
        print("Migration complete.")
    except Exception as e:
        print("Migration failed:", e)
        conn.rollback()
        sys.exit(1)
    finally:
        conn.close()


if __name__ == '__main__':
    main()
