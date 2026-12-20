"""Prove check_training.py rejects a register that breaks one of its rules.

Each case edits a copy of training.yaml and runs the check on the copy.
Run from the repository root: python infra/identity/test_check_training.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_training.py')
ORIG = open(os.path.join(HERE, 'training.yaml'), encoding='utf-8').read()
CASES = {
    # (1)
    'KESTREL owning a DoD course': ('    delivered_by: DoD\n    where: Joint Knowledge Online\n    before: account\n    cycle_months: 12\n    # AT-2',
                                    '    delivered_by: DoD\n    owner: Security Team\n    where: Joint Knowledge Online\n    before: account\n    cycle_months: 12\n    # AT-2'),
    'a DoD course due after the account': ('    where: Joint Knowledge Online\n    before: account\n    cycle_months: 12\n    topics: [CUI',
                                           '    where: Joint Knowledge Online\n    before: role\n    cycle_months: 12\n    topics: [CUI'),
    'a baseline every two years': ('    before: account\n    cycle_months: 12\n    topics: [CUI', '    before: account\n    cycle_months: 24\n    topics: [CUI'),
    'an AT-2 topic left out': ('[insider threat indicators, social engineering, social mining,', '[social engineering, social mining,'),
    'a briefing that teaches no reporting': ('    topics: [reporting a suspected incident or spill, reporting insider threat indicators to the PSO, reporting suspicious communications, reporting anomalous system behavior, reporting AI output that breaks the responsible AI policy]',
                                             '    topics: [the program mission]'),
    # (2)
    'a bundle with no curriculum or reason': ('  - { bundle: program-office, reason: Program Office staff hold no technical access beyond shared reports and the service desk }\n', ''),
    'a bundle both covered and exempt': ('  - { bundle: cssp-analyst,', '  - { bundle: developer, reason: x }\n  - { bundle: cssp-analyst,'),
    'a curriculum for a bundle that does not exist': ('applies_to: { bundles: [security-analyst] }', 'applies_to: { bundles: [security-analyst, auditor] }'),
    'Tier 1 left out': ('applies_to: { privileged_tiers: [tier0, tier1] }', 'applies_to: { privileged_tiers: [tier0] }'),
    # (3)
    'privileged roles without qualification': ('    ready_by_phase: 1\n    dcwf: true\n  - id: security-operations', '    ready_by_phase: 1\n    dcwf: false\n  - id: security-operations'),
    'security roles without qualification': ('    ready_by_phase: 1\n    dcwf: true\n  - id: secure-development', '    ready_by_phase: 1\n    dcwf: false\n  - id: secure-development'),
    # (4)
    'a curriculum due after the role starts': ('    before: role\n    cycle_months: 12\n    ready_by_phase: 1\n    dcwf: false\n  - id: model-and-data',
                                               '    before: account-review\n    cycle_months: 12\n    ready_by_phase: 1\n    dcwf: false\n  - id: model-and-data'),
    'a curriculum ready too late': ('    ready_by_phase: 1\n    dcwf: false\n  - id: service-desk', '    ready_by_phase: 2\n    dcwf: false\n  - id: service-desk'),
    # (5)
    'an unknown exempt status': ('  - { status: partner,', '  - { status: visitor,'),
    'government staff exempt': ('  - { status: partner,', '  - { status: government, reason: x }\n  - { status: partner,'),
    # (6)
    'a retention class the DMP lacks': ('  retention: { dmp_row: 18, what: Access requests and approvals }', '  retention: { dmp_row: 18, what: Training files }'),
    'another verifier': ('  verified_by: IT Operations', '  verified_by: The person themselves'),
    # (7)
    'a grace period': ('  grace_days: 0', '  grace_days: 30'),
    'a Tier 0 lapse handled by the play': ('  tier0: task', '  tier0: disable'),
    'a weekly run': ('  runs: daily', '  runs: weekly'),
    'an account gate on the wrong playbook': ('    account: enroll-person.yml', '    account: sync-personnel.yml'),
    'a role gate on the wrong request': ('    role: Access Request', '    role: Account Enrollment'),
    # (8)
    'privacy training dropping the service desk': ('[imagery-analyst, signals-analyst, data-engineer, it-operations, security-analyst]',
                                                   '[imagery-analyst, signals-analyst, data-engineer, security-analyst]'),
    # (9)
    'a curriculum the procedures do not name': ('    title: Service Desk Identity Verification', '    title: Help Desk Basics'),
    'a reminder window the procedures do not state': ('  remind_days_before: [30, 7]', '  remind_days_before: [45, 7]'),
    'a missing delivery record': ('  delivery: evidence/GV-2.3.1/delivery-enterprise-email.md', '  delivery: evidence/GV-2.3.1/delivery-email.md'),
}

failed = []
def run(text):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'training.yaml')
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
print(f'check_training.py rejected all {len(CASES)} broken copies')
