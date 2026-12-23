"""Prove check_access_reviews.py rejects a register or record that breaks one of its rules.

Register cases edit a copy of access-reviews.yaml. Record cases write a closed instance
record into a temporary folder, and the due-date case moves the clock past the first
instance. Each runs the check on the copy.
Run from the repository root: python infra/identity/test_check_access_reviews.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_access_reviews.py')
ORIG = open(os.path.join(HERE, 'access-reviews.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    # (1)
    'a cadence unlike the AMP': ('covers: Members of each pool\'s access package\n    cadence: quarterly', 'covers: Members of each pool\'s access package\n    cadence: semiannual'),
    'a reviewer unlike the AMP': ('reviewer: The sponsor named in each agreement or case', 'reviewer: The ISSM'),
    'an objective the AMP does not state': ('  - holds the right role', '  - holds the right role\n  - is signed by the AO'),
    # (2)
    'a bundle no campaign reviews': ('bundles: [uas-operator, ot-maintainer]', 'bundles: [uas-operator]'),
    'a bundle in two campaigns': ('bundles: [cssp-analyst, penetration-tester]', 'bundles: [cssp-analyst, penetration-tester, developer]'),
    # (3)
    'operators reviewed each half year': ('covers: Operator roles and approval rights for AI agent actions\n    cadence: quarterly', 'covers: Operator roles and approval rights for AI agent actions\n    cadence: semiannual'),
    # (4)
    'a scope group the Entra root lacks': ('key: data-engineer, reviewers: [data-lead]', 'key: data-steward, reviewers: [data-lead]'),
    'a privileged group in no review': ('      - { var: admin_groups, key: KESTREL EDR Responders, reviewers: [issm], cloud: true }\n', ''),
    'a synchronized group applying its own decisions': ('key: tier0_accounts, reviewers: [issm] }', 'key: tier0_accounts, reviewers: [issm], cloud: true }'),
    'an unknown reviewer group': ('key: signals-analyst, reviewers: [mt2-product-owner]', 'key: signals-analyst, reviewers: [mt2-lead]'),
    # (5)
    'a month-long instance': ('  duration_days: 14', '  duration_days: 30'),
    'undecided access kept': ('  on_no_decision: Deny', '  on_no_decision: Approve'),
    'slow removals': ('  apply_within_days: 5', '  apply_within_days: 30'),
    'no escalation to the ISSM': ('    - { day: 13, action: escalate, to: issm }', '    - { day: 13, action: remind, to: reviewer }'),
}

GOOD = """campaign: operators
instance: 2029-Q1
opened: 2029-01-04
closed: 2029-01-18
decisions:
  - { subject: op1@kestrel.mil, entitlement: KESTREL-FLT-UAS-Operators, reviewer: lead@kestrel.mil, decision: keep, justification: Flies weekly }
  - { subject: op2@kestrel.mil, entitlement: KESTREL-FLT-UAS-Operators, reviewer: lead@kestrel.mil, decision: revoke, justification: "" }
removals:
  - { subject: op2@kestrel.mil, entitlement: KESTREL-FLT-UAS-Operators, ticket: KSD-4101, applied: 2029-01-20, verified: true }
"""
RECORD_CASES = {
    'a self-review': ('reviewer: lead@kestrel.mil, decision: keep', 'reviewer: op1@kestrel.mil, decision: keep'),
    'a keep without a justification': ('justification: Flies weekly', 'justification: ""'),
    'a denial never removed': ('removals:\n  - { subject: op2@kestrel.mil, entitlement: KESTREL-FLT-UAS-Operators, ticket: KSD-4101, applied: 2029-01-20, verified: true }\n', 'removals: []\n'),
    'a removal without a ticket': ('ticket: KSD-4101', 'ticket: ""'),
    'a late removal': ('applied: 2029-01-20', 'applied: 2029-02-20'),
    'an unverified removal': ('verified: true', 'verified: false'),
    'an instance open a month': ('closed: 2029-01-18', 'closed: 2029-02-18'),
    'a record for the wrong quarter': ('instance: 2029-Q1', 'instance: 2029-Q2'),
}

failed = []
def run(text, record=None, clock=None):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'access-reviews.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        recs = os.path.join(d, 'records')
        os.mkdir(recs)
        if record is not None:
            open(os.path.join(recs, 'operators-2029-Q1.yaml'), 'w', encoding='utf-8').write(record)
        # The temporary folder holds one record at most, so the clock defaults to the day the
        # first instances' records fall due, before any is owed.
        cmd = [sys.executable, CHECK, p, '--records', recs, '--clock', clock or '2029-01-30']
        return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')

def expect(name, r):
    if r.returncode == 0:
        failed.append(f'{name}: the check accepted it')
    else:
        print(f'rejected {name}: {r.stdout.strip().splitlines()[0]}')

if run(ORIG).returncode != 0:
    failed.append('the unchanged register')
r = run(ORIG, GOOD)
if r.returncode != 0:
    failed.append(f'a good record: {r.stdout.strip()}')
for name, (old, new) in CASES.items():
    if old not in ORIG:
        failed.append(f'{name}: the text to change is not in the register')
        continue
    expect(name, run(ORIG.replace(old, new, 1)))
for name, (old, new) in RECORD_CASES.items():
    if old not in GOOD:
        failed.append(f'{name}: the text to change is not in the record')
        continue
    expect(name, run(ORIG, GOOD.replace(old, new, 1)))
# Far past the first quarter, every campaign owes records it does not have.
expect('a closed instance with no record', run(ORIG, None, '2099-01-01'))

if failed:
    print('\n'.join(failed))
    sys.exit(1)
print(f'check_access_reviews.py rejected all {len(CASES) + len(RECORD_CASES) + 1} broken copies')
