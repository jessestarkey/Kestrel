"""Test the VPMP clock an intake record selects. Run: python infra/pipeline/scripts/test_vpmp_clock.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vpmp_clock import clock


def record(exposure, agents='No', status='Approved'):
    return {'record': 'Example', 'status': status, 'answers': {'Users and exposure': exposure, 'Called by AI agents': agents}}


CASES = [
    ('internal users only', record('Internal users'), 'vpmp-standard'),
    ('mission partners', record('Internal users, Mission partners'), 'vpmp-faster'),
    ('internet-facing, still to be confirmed', record('Internet-facing endpoints [ANSWER REQUIRED]'), 'vpmp-faster'),
    ('public users', record('Public users'), 'vpmp-faster'),
    ('called by AI agents', record('Internal users', agents="Yes"), 'vpmp-faster'),
]
REFUSED = [
    ('a declined request', record('Internal users', status='Declined')),
    ('a record with no exposure answer', {'record': 'Example', 'status': 'Approved', 'answers': {'Called by AI agents': 'No'}}),
]
failed = 0
for name, r, want in CASES:
    got = clock(r)
    failed += got != want
    print(f"{'ok' if got == want else 'WRONG'}: {name} -> {got}")
for name, r in REFUSED:
    try:
        clock(r)
        failed += 1
        print(f'ACCEPTED: {name}')
    except ValueError:
        print(f'refused: {name}')
if failed:
    sys.exit(f'{failed} cases wrong')
print(f'{len(CASES)} clocks chosen and {len(REFUSED)} records refused as expected')
