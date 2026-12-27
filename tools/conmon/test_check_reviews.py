"""Prove check_reviews.py rejects a broken ConMon review record.

Each case edits a copy of reviews.yaml. Dates count back from the demo clock.
Run from the repository root: python tools/conmon/test_check_reviews.py
"""
import copy, datetime, json, os, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
REG = yaml.safe_load(open(os.path.join(HERE, 'reviews.yaml'), encoding='utf-8'))
ago = lambda n: (CLOCK - datetime.timedelta(days=n)).isoformat()
ch = lambda r, i=0: next(x for x in reversed(r['reviews']) if x.get('changes'))['changes'][i]
ANALYSIS = {'results': 'Six months of metrics', 'proposed': []}


def analyses(*days_ago):
    def f(r):
        r['full_plan_approved'] = ago(300)
        r['analyses'] = [dict(ANALYSIS, date=ago(d)) for d in days_ago]
    return f


CASES = [
    ('the real record passes', None, None),
    ('an approved change with the AO decision passes', None, lambda r: ch(r).update(decision='approved', ao_decision='CCB-2028-001', decided=ago(0))),
    ('analyses every six months after the full plan pass', None, analyses(150, 20)),
    ('a stale review fails', 'is not within', lambda r: r.update(reviews=[dict(r['reviews'][-1], date=ago(400))])),
    ('a review that skipped metrics fails', 'Section 1 holds', lambda r: r['reviews'][-1].update(metrics_read=30)),
    ('a plan version the history lacks fails', 'does not hold', lambda r: r['reviews'][-1].update(plan_version='9.9')),
    ('a review by someone else fails', "must be the ISSM's", lambda r: r['reviews'][-1].update(by='Jordan Ellery, PMO ISSE')),
    ('a change to a section the plan lacks fails', 'needs a section', lambda r: ch(r).update(section='9. Nowhere')),
    ('an unknown decision fails', 'decision must be', lambda r: ch(r).update(decision='maybe')),
    ('an approval with no AO decision fails', 'approved without', lambda r: (ch(r).update(decision='approved'), ch(r).pop('ao_decision', None))),
    ('two changes sharing an id fail', 'share the id', lambda r: ch(r, 1).update(id=ch(r)['id'])),
    ('no analysis six months after the full plan fails', 'no trend analysis', analyses()),
    ('a gap between analyses fails', 'without an analysis', analyses(290, 20)),
    ('an analysis with no results fails', 'must record the results', lambda r: (analyses(20)(r), r['analyses'][0].pop('results'))),
    ('an analysis before the full plan is approved fails', 'approval date is not', lambda r: (r.pop('full_plan_approved', None), r.update(analyses=[dict(ANALYSIS, date=ago(10))]))),
]
failed = 0
for name, expect, edit in CASES:
    reg = copy.deepcopy(REG)
    if edit:
        edit(reg)
    fd, path = tempfile.mkstemp(suffix='.yaml')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        yaml.safe_dump(reg, f, sort_keys=False, allow_unicode=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_reviews.py'), path], capture_output=True, text=True, encoding='utf-8', errors='replace')
    os.remove(path)
    ok = r.returncode == 0 if expect is None else (r.returncode != 0 and expect in r.stdout)
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{failed} of {len(CASES)} cases failed')
print(f'All {len(CASES)} cases behaved as expected')
