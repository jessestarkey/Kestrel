"""Prove fleet_approval.py routes each fleet action as the ratings require. RS-3.3.2.

Run from the repository root: python infra/response/test_fleet_approval.py
"""
import datetime, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fleet_approval import decide

AT = datetime.datetime(2099, 1, 1, 12, 0)
CASES = [
    ('a station in flight is never contained', 'spare-gcs-01', 'airborne', 'prohibited', 'procedure MC-1'),
    ('a station on the ground waits for operations', 'spare-gcs-01', 'ground', 'operations-approval', 'by 12:10Z'),
    ('a datalink in flight is never contained', 'spare-gdt-01', 'airborne', 'prohibited', 'procedure MC-3'),
    ('an airborne aircraft is only grounded', 'Aircraft', 'airborne', 'prohibited', 'procedure MC-4'),
    ('a conduit cut in flight lasts 4 hours', "An operating site's conduit, cut at the data center side", 'airborne', 'operations-approval', 'lasts 4 hours'),
    ('site services on the ground are Fleet Operations own', 'gs-spares-nios-01', 'ground', 'fleet-operations', 'procedure MC-8'),
    ('an unknown device needs approval', 'unknown-device-99', 'ground', 'operations-approval', 'not established'),
    ('an unanswered request stays held', 'spare-lre-01', 'ground', 'operations-approval', 'stays held'),
]

failed = []
for name, target, state, rating, says in CASES:
    got, lines = decide(target, state, 'SEC-TEST', AT)
    ok = got == rating and says in ' '.join(lines)
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)
try:
    decide('spare-gcs-01', 'hovering', 'SEC-TEST', AT)
    failed.append('an unknown state is refused')
except ValueError:
    pass
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES) + 1} routing cases behave as the ratings require')
