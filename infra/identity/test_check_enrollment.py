"""Prove check_enrollment.py rejects a register that breaks one of its rules.

Each case edits a copy of enrollment.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_enrollment.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_enrollment.py')
ORIG = open(os.path.join(HERE, 'enrollment.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'a CAC holder below IAL3': ('    ial: IAL3\n    authentication: dod\n    proofing: cac\n    statuses: [cssp, penetration-tester]',
                                '    ial: IAL2\n    authentication: dod\n    proofing: cac\n    statuses: [cssp, penetration-tester]'),
    'a sign-in population the policy lacks': ('    authentication: vendors\n', '    authentication: contractors\n'),
    'an undefined proofing route': ('    proofing: sponsor-attestation\n    statuses: [vendor]', '    proofing: video-call\n    statuses: [vendor]'),
    'KESTREL proofing on its own': ('    in_person_by: A DoD ID card office, through RAPIDS, against the person\'s DEERS record\n    issued_by_kestrel: false',
                                    '    in_person_by: A DoD ID card office, through RAPIDS, against the person\'s DEERS record\n    issued_by_kestrel: true'),
    'remote proofing': ('  remote_proofing: false', '  remote_proofing: true'),
    'an unknown status': ('    statuses: [cssp, penetration-tester]', '    statuses: [cssp, auditor]'),
    # (2)
    'a status without a sponsor': ("      vendor: Fleet Operations' operations lead, per support case\n", ''),
    'a performer sponsor unlike the credential register': ("      performer: The program office's Trusted Agents, in DMDC's Trusted Associate Sponsorship System",
                                                           '      performer: The performer\'s security officer'),
    # (3)
    'a short anchor': ("anchor_pattern: '^[0-9]{10}$'", "anchor_pattern: '^[0-9]{6}$'"),
    'another binding playbook': ('  card_binding: bind-cac.yml', '  card_binding: create-vendor-account.yml'),
    'two user accounts per person': ('  user_accounts_per_anchor: 1', '  user_accounts_per_anchor: 2'),
    # (4)
    'two marks on one attribute': ('    citizenship: extensionAttribute3', '    citizenship: extensionAttribute2'),
    'a mark Entra Connect does not carry': ('    personnel_category: extensionAttribute2', '    personnel_category: employeeType'),
    'two statuses sharing a prefix': ('prefix: "PEN"', 'prefix: "CSSP"'),
    'a prefix on government staff': ('{ id: government, prefix: ""', '{ id: government, prefix: "GOV"'),
    'a vendor marked organizational': ('{ id: vendor, prefix: "VND", non_organizational: true }', '{ id: vendor, prefix: "VND", non_organizational: false }'),
    'no contractor mark': ('personnel_categories: [military, civilian, contractor, foreign]', 'personnel_categories: [military, civilian, foreign]'),
    # (5)
    'an account staged enabled': ('  staged_enabled: false', '  staged_enabled: true'),
    'a baseline group': ('  baseline_groups: []', '  baseline_groups: [KESTREL-All-Users]'),
    # (6)
    'a trigger the AMP does not state': ('detected_by: personnel_sync.py, disable: true }\nreturning',
                                         'detected_by: personnel_sync.py, disable: true }\n  - { trigger: The person changes desks, detected_by: personnel_sync.py, disable: true }\nreturning'),
    'a return period unlike the AMP': ('returning_after_months: 12', 'returning_after_months: 18'),
    'an IAL unlike the AMP': ('    ial: IAL2\n    authentication: vendors', '    ial: IAL1\n    authentication: vendors'),
    # (7)
    'a status with no address of record': ('  - { status: [vendor], address:', '  - { status: [], address:'),
    # (8)
    'overlapping feeds': ('    statuses: [performer]\n    full_extract', '    statuses: [performer, government]\n    full_extract'),
    'a feed covering an outside party': ('    statuses: [government]\n    full_extract', '    statuses: [government, cssp]\n    full_extract'),
    'a weekly extract': ('    full_extract: daily\n    event_within_hours: 4\n  - id: performer', '    full_extract: weekly\n    event_within_hours: 4\n  - id: performer'),
    'a feed without separation dates': ('email, state, separation_date]', 'email, state]'),
    'a slow departure': ('  disable_within_hours: 24', '  disable_within_hours: 72'),
    'absence ignored': ('  absent_means_departed: true', '  absent_means_departed: false'),
    'no halt for a truncated file': ('  halt_share: 0.10', '  halt_share: 1.0'),
    'a departure leaving the card bound': ('    - Remove the card binding with revoke-cac-binding.yml, case departure\n', ''),
    'departed accounts left in place': ('  disabled_ou: "OU=Disabled"', '  disabled_ou: "OU=Users"'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'enrollment.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, encoding='utf-8')

if run(ORIG).returncode != 0:
    failed.append('the unchanged register')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the register')
        continue
    r = run(ORIG.replace(old, new, 1))
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_enrollment.py rejected all {len(CASES)} broken copies')
