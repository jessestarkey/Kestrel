"""Test the VPMP tags an intake record selects. Run: python infra/pipeline/scripts/test_vpmp_clock.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vpmp_clock import clock


TIERS = {'Platform Prod': 'tier1', 'ML Prod': 'tier2', 'ML Dev/Test': 'tier3'}


def record(exposure, agents='No', status='Approved', host='Somewhere else'):
    return {'record': 'Example', 'status': status, 'fields': {'host': host},
            'answers': {'Users and exposure': exposure, 'Called by AI agents': agents}}


CASES = [
    ('internal users only', record('Internal users'), 'exposure-internal'),
    ('mission partners', record('Internal users, Mission partners'), 'exposure-public'),
    ('internet-facing, still to be confirmed', record('Internet-facing endpoints [ANSWER REQUIRED]'), 'exposure-public'),
    ('public users', record('Public users'), 'exposure-public'),
    ('called by AI agents', record('Internal users', agents="Yes"), 'exposure-internal,agent-callable'),
    ('hosted in a tier1 segment', record('Internal users', host='Platform Prod, working through GitLab'), 'exposure-internal,criticality-tier1'),
    ('a host naming no segment first', record('Internal users', host='The aircraft, with training in ML Dev/Test'), 'exposure-internal'),
]
REFUSED = [
    ('a declined request', record('Internal users', status='Declined')),
    ('a record with no exposure answer', {'record': 'Example', 'status': 'Approved', 'answers': {'Called by AI agents': 'No'}}),
]
failed = 0
for name, r, want in CASES:
    got = clock(r, TIERS)
    failed += got != want
    print(f"{'ok' if got == want else 'WRONG'}: {name} -> {got}")
for name, r in REFUSED:
    try:
        clock(r, TIERS)
        failed += 1
        print(f'ACCEPTED: {name}')
    except ValueError:
        print(f'refused: {name}')
if failed:
    sys.exit(f'{failed} cases wrong')
print(f'{len(CASES)} tag sets chosen and {len(REFUSED)} records refused as expected')
