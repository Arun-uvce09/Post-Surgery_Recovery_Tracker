#!/usr/bin/env python3
import sys
import os

# Add project root to path so `backend` package can be imported when run as a script
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from backend.models.models import init_recovery_db


if __name__ == '__main__':
    print('Running init_recovery_db() to ensure recovery tables exist...')
    init_recovery_db()
    print('init_recovery_db() finished.')
