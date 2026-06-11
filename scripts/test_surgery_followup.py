from backend.models.models import init_recovery_db, add_surgery, get_surgeries, add_followup_visit, get_followup_visits

# Initialize DB (safe to call)
init_recovery_db()

# For testing, find a patient id (1) - adjust as needed
patient_id = 1

print('Adding sample surgery...')
sid = add_surgery(patient_id, 'Appendectomy', '2025-11-10', 'Laparoscopic, no complications')
print('Surgery id:', sid)

print('Adding sample followup...')
fid = add_followup_visit(patient_id, '2025-12-01', 'Check incision, remove stitches')
print('FollowUp id:', fid)

print('\nSurgeries:')
for s in get_surgeries(patient_id):
    print(s)

print('\nFollowups:')
for f in get_followup_visits(patient_id):
    print(f)
