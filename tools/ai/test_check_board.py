"""Prove check_board.py accepts a sound board record and rejects copies that break the charter.

The real register holds no decisions yet, so the sound sample adds one of each kind:
an approval, an approval with conditions for a partner-release use case, a Low desk
review, a rejection, a certified use case whose conditions and threat model closed
first, and an overdue condition the board escalated. Every approval carries the
standing threat model condition. The mission-planning agent stays undecided, as
submitted from its filed intake record. Each case breaks the sample one way and expects the check
to fail for that reason.
Run from the repository root: python tools/ai/test_check_board.py
"""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
BOARD = yaml.safe_load(open(os.path.join(HERE, 'board.yaml'), encoding='utf-8'))
REG = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
RECORDS = os.path.join(ROOT, 'infra', 'jira', 'records')
FULL = ['chair', 'pmo-isse', 'privacy', 'counsel', 'ml-lead', 'sponsor']


def ago(days):
    return (CLOCK - datetime.timedelta(days=days)).isoformat()


def received():
    """A date at most five business days before the clock."""
    d, n = CLOCK, 0
    while n < 5:
        d -= datetime.timedelta(days=1)
        n += d.weekday() < 5
    return d.isoformat()


def decision(did, uid, outcome, path='board', present=FULL, **kw):
    tier = next(u['tier'] for u in REG['use_cases'] if u['id'] == uid)
    return dict(id=did, use_case=uid, received=received(), date=CLOCK.isoformat(), path=path, present=list(present), tier=tier, outcome=outcome, **kw)


def sample():
    board, reg = copy.deepcopy(BOARD), copy.deepcopy(REG)
    for u in reg['use_cases']:
        u['status'] = 'proposed'
        u.pop('decision', None)
    board['decisions'] = [
        decision('AIRB-2027-001', 'AIUC-002', 'approved', threat_model={'due': ago(-90)}),
        decision('AIRB-2027-002', 'AIUC-003', 'conditions', present=FULL + ['fdo'], threat_model={'due': ago(-90)},
                 conditions=[{'text': 'Measure missed detections on partner imagery', 'owner': 'ML Team lead', 'due': ago(-60)}]),
        decision('AIRB-2027-003', 'AIUC-006', 'approved', path='desk', present=['pmo-isse'], threat_model={'due': ago(-90)}),
        decision('AIRB-2027-004', 'AIUC-007', 'rejected', basis='Its notes keep developer data with no retention limit',
                 route_back='Resubmit with the AISP Section 9 memory scope'),
        decision('AIRB-2027-005', 'AIUC-001', 'conditions', threat_model={'due': ago(1), 'closed': ago(1), 'evidence': 'evidence/AI/AI-1/AI-1.7/AI-1.7.1'},
                 conditions=[{'text': 'Red team the cueing display', 'owner': 'ML Team lead', 'due': ago(1), 'closed': ago(1), 'evidence': 'evidence/AI/AI-6/AI-6.1/AI-6.1.1'}]),
        decision('AIRB-2027-006', 'AIUC-004', 'conditions', threat_model={'due': ago(-90)},
                 conditions=[{'text': 'Cite sources in every answer', 'owner': "Mission Team 1's mission lead", 'due': ago(2)}]),
    ]
    board['escalations'] = [{'decision': 'AIRB-2027-006', 'date': ago(1), 'what': 'The citation condition', 'outcome': 'Extended a month'}]
    by = {u['id']: u for u in reg['use_cases']}
    for uid, did in (('AIUC-002', 'AIRB-2027-001'), ('AIUC-003', 'AIRB-2027-002'), ('AIUC-001', 'AIRB-2027-005')):
        by[uid].update(status='approved', decision=did)
    by['AIUC-001']['certified'] = CLOCK.isoformat()
    return board, reg


def run(board, reg, submitted=None):
    with tempfile.TemporaryDirectory() as tmp:
        paths = [os.path.join(tmp, 'board.yaml'), os.path.join(tmp, 'use-cases.yaml')]
        for p, data in zip(paths, (board, reg)):
            yaml.safe_dump(data, open(p, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        records = os.path.join(tmp, 'records')
        shutil.copytree(RECORDS, records)
        if submitted:
            path = os.path.join(records, submitted[0] + '.yaml')
            rec = yaml.safe_load(open(path, encoding='utf-8'))
            rec['ai']['submitted'] = submitted[1]
            yaml.safe_dump(rec, open(path, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        env = dict(os.environ, AI_CHECK_RECORDS=records)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_board.py')] + paths, capture_output=True, text=True, env=env)
        return r.returncode, r.stdout + r.stderr


def dec(board, did):
    return next(d for d in board['decisions'] if d['id'] == did)


def uc(reg, uid):
    return next(u for u in reg['use_cases'] if u['id'] == uid)


CASES = [
    ('the real register passes', None, None),
    ('the sound sample passes', None, lambda b, r: None),
    ('a charter not from the program manager fails', 'chartered by the program manager', lambda b, r: b['chartered'].update(by='Ruth Castellanos, chief engineer')),
    ('a position without a holder fails', 'privacy has no holder', lambda b, r: b['members'][2].pop('holder')),
    ('a chair other than the chief engineer fails', 'not the chief engineer', lambda b, r: b['members'][0].update(holder='Jordan Ellery')),
    ('a turnaround the charter does not set fails', 'Moderate turnaround', lambda b, r: b['turnaround']['Moderate'].update(days=15)),
    ('a decision on an unknown use case fails', 'does not hold', lambda b, r: dec(b, 'AIRB-2027-001').update(use_case='AIUC-099')),
    ('a decision recording the wrong tier fails', 'but the inventory has', lambda b, r: dec(b, 'AIRB-2027-001').update(tier='Low')),
    ('a Moderate use case on the desk path fails', 'may not', lambda b, r: dec(b, 'AIRB-2027-001').update(path='desk')),
    ('a decision beyond its turnaround fails', 'beyond the', lambda b, r: dec(b, 'AIRB-2027-001').update(received=ago(30))),
    ('a decision after the clock fails', 'after the demo clock', lambda b, r: dec(b, 'AIRB-2027-001').update(date=ago(-2))),
    ('a board review without the ML Team lead fails', 'lacked quorum', lambda b, r: dec(b, 'AIRB-2027-001')['present'].remove('ml-lead')),
    ('a partner-release review without the foreign disclosure officer fails', 'foreign disclosure officer',
     lambda b, r: dec(b, 'AIRB-2027-002')['present'].remove('fdo')),
    ('a desk review without the PMO ISSE fails', 'without the PMO ISSE', lambda b, r: dec(b, 'AIRB-2027-003').update(present=['chair'])),
    ('a condition without an owner fails', 'lacks its text, owner', lambda b, r: dec(b, 'AIRB-2027-002')['conditions'][0].pop('owner')),
    ('a rejection without a route back fails', 'route back', lambda b, r: dec(b, 'AIRB-2027-004').pop('route_back')),
    ('a decision replacing an unknown one fails', 'replaces', lambda b, r: dec(b, 'AIRB-2027-001').update(replaces='AIRB-2026-999')),
    ('an inventory approval naming a rejection fails', 'not a decision approving it',
     lambda b, r: uc(r, 'AIUC-007').update(status='approved', intake='SD-1101', decision='AIRB-2027-004')),
    ('a platform model with no admitting decision fails', 'no board decision admitting',
     lambda b, r: r['platform_models'].append({'model': 'embedding', 'sponsor': 'ML Team lead', 'tier': 'Moderate', 'removal_review': ago(-90)})),
    ('certification before a condition closed fails', 'before condition',
     lambda b, r: dec(b, 'AIRB-2027-005')['conditions'][0].update(closed=ago(-1))),
    ('an overdue condition never escalated fails', 'not escalated', lambda b, r: b.update(escalations=[])),
    ('an approval without the threat model condition fails', 'standing condition', lambda b, r: dec(b, 'AIRB-2027-001').pop('threat_model')),
    ('certification before the threat model closed fails', 'the finished threat model',
     lambda b, r: dec(b, 'AIRB-2027-005')['threat_model'].pop('closed')),
    ('an overdue threat model never escalated fails', 'not escalated', lambda b, r: dec(b, 'AIRB-2027-001')['threat_model'].update(due=ago(3))),
    ('a submission undecided past its turnaround fails', 'still undecided', 'submitted'),
    ('an escalation naming an unknown decision fails', 'names no decision',
     lambda b, r: b['escalations'].append({'decision': 'AIRB-2027-099', 'date': ago(1), 'what': 'A dispute'})),
    ('a catalog decision without counsel or privacy fails', 'lacked quorum',
     lambda b, r: b['catalog_decisions'][0].update(present=['chair', 'pmo-isse', 'ml-lead'])),
    ('a catalog decision beyond the board turnaround fails', 'beyond the board turnaround',
     lambda b, r: b['catalog_decisions'][0].update(received=ago(30), date=CLOCK.isoformat())),
    ('a catalog decision after the clock fails', 'after the demo clock',
     lambda b, r: b['catalog_decisions'][0].update(date=ago(-2))),
    ('a catalog decision naming no entries fails', 'names no entries', lambda b, r: b['catalog_decisions'][0].update(entries=[])),
    ('a catalog decision reusing a use case decision ID fails', 'both a use case decision',
     lambda b, r: b['catalog_decisions'][0].update(id='AIRB-2027-001')),
]

failed = 0
for name, expect, edit in CASES:
    if edit is None:
        board, reg = copy.deepcopy(BOARD), copy.deepcopy(REG)
    elif edit == 'submitted':
        board, reg = sample()
    else:
        board, reg = sample()
        edit(board, reg)
    # The sample leaves the mission-planning agent undecided, so its submission is dated within
    # the turnaround, whatever the clock says, unless the case is testing an overdue one.
    when = ago(30) if edit == 'submitted' else received() if edit is not None else None
    code, out = run(board, reg, ('ai-mission-planning-agent', when) if when else None)
    ok = code == 0 if expect is None else (code != 0 and expect in out)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + out))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
