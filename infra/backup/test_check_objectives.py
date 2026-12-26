"""Prove check_objectives.py holds measured restores to the recovery objectives.

Each case edits a copy of objective-validation.yaml. Dates count back from the demo
clock, never from today. Run from the repository root: python infra/backup/test_check_objectives.py
"""
import copy, datetime, json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
REG = yaml.safe_load(open(os.path.join(HERE, 'objective-validation.yaml'), encoding='utf-8'))
PM = REG['owner']
ago = lambda n: (CLOCK - datetime.timedelta(days=n)).isoformat()


def base(reg):
    """Results since the last review: one restore inside its objective and one that missed, since closed."""
    reg['measurements'] += [
        {'id': 'M-1', 'system': 'Identity provider and directory', 'objective': '4h', 'source': 'restore test', 'date': ago(3), 'elapsed': 200, 'data_lost': 10},
        {'id': 'M-2', 'system': 'Mission data lake', 'objective': '24h', 'source': 'failover exercise', 'date': ago(2), 'elapsed': 1600, 'data_lost': 600},
    ]
    # The register's own gaps stay, so the case's gap is always the last one.
    reg['gaps'] = (reg.get('gaps') or []) + [{'id': 'G-1', 'measurement': 'M-2', 'disposition': 'engineering change', 'change': 'CR-0001', 'due': ago(-90), 'approved_by': PM, 'approved': ago(1)}]
    since = sum(1 for m in reg['measurements'] if str(m['date']) > str(reg['reviews'][-1]['date']))
    reg['reviews'].append({'date': ago(0), 'by': PM, 'measurements_reviewed': since, 'gaps_open': 0, 'finding': 'One miss, closed by an engineering change'})


def miss_unrecorded(r):
    base(r)
    r['gaps'] = []
    r['reviews'][-1]['gaps_open'] = 0


def revised_not_carried(r):
    base(r)
    r['gaps'][-1].update(disposition='revised objective', acceptance='ACC-2028-001')


def set_gap(**kw):
    def f(r):
        base(r)
        r['gaps'][-1].update(kw)
    return f


def set_meas(**kw):
    def f(r):
        base(r)
        r['measurements'][-2].update(kw)
    return f


CASES = [
    ('the real register passes', None, None),
    ('a year of results with a closed gap passes', None, base),
    ('a missed objective with no gap fails', 'has 0 gaps', miss_unrecorded),
    ('a gap on a restore that met its objective fails', 'did not miss', lambda r: (base(r), r['gaps'].append({'id': 'G-2', 'measurement': 'M-1'}))),
    ('a system the baseline lacks fails', 'not in the backup baseline', set_meas(system='Coffee machine')),
    ('the wrong objective for a system fails', 'is not Identity', set_meas(objective='24h')),
    ('a measurement after the clock fails', 'after the demo clock', set_meas(date=ago(-2))),
    ('a measurement with no data loss fails', 'data lost in minutes', set_meas(data_lost=None)),
    ('a disposition the plan does not define fails', 'disposition must be', set_gap(disposition='ignore')),
    ('a disposition someone else approved fails', 'only the program manager', set_gap(approved_by='Ruth Castellanos, chief engineer')),
    ('an engineering change with no change request fails', 'names its change request', set_gap(change=None)),
    ('a revised objective the analysis never carried fails', 'still carries', revised_not_carried),
    ('a revised objective with no acceptance fails', 'names its risk acceptance', set_gap(disposition='revised objective', acceptance='ACC-9999-001')),
    ('a stale review fails', 'is not within', lambda r: r['reviews'][-1].update(date=ago(400))),
    ('a review that miscounts its results fails', 'fall in its period', lambda r: (base(r), r['reviews'][-1].update(measurements_reviewed=1))),
    ('an open gap the review does not count fails', 'open gaps', lambda r: (base(r), r['gaps'][-1].pop('approved'))),
]

failed = 0
for name, expect, edit in CASES:
    reg = copy.deepcopy(REG)
    if edit:
        edit(reg)
    fd, path = tempfile.mkstemp(suffix='.yaml')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_objectives.py'), path], capture_output=True, text=True)
    os.remove(path)
    ok = r.returncode == 0 if expect is None else (r.returncode != 0 and expect in r.stdout)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
