"""Prove the ranking orders a sample queue as the charter says, and that check_ranking.py
accepts the committed model and rejects broken copies.

The sound sample adds one deviation and dates it from the demo clock, so no case depends
on a calendar date. Copies are written outside the repository.
Run from the repository root: python tools/risk/test_check_ranking.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import ranking

CHECK = os.path.join(HERE, 'check_ranking.py')
BASE = yaml.safe_load(open(os.path.join(HERE, 'ranking.yaml'), encoding='utf-8'))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
TMP = tempfile.mkdtemp()
failures = []

# The order. A directive comes first whatever its score, then the triage finding and the
# known exploited Tier 0 flaw, then the rest by score, with a tie going to the earlier
# deadline and then the older finding.
sample = yaml.safe_load(open(os.path.join(HERE, 'fixtures', 'ranking-sample.yaml'), encoding='utf-8'))['findings']
got = [f['id'] for f in ranking.rank(sample)]
want = ['VULN-504', 'VULN-503', 'VULN-502', 'VULN-506', 'RISK-2099-001', 'VULN-501', 'RISK-2099-002', 'VULN-505']
if got != want:
    failures.append(f'the sample ranks {got}, expected {want}')
fleet_kev = dict(sample[5], kev=True)
if ranking.rank([fleet_kev])[0]['rank_class'] != 'exploited-critical':
    failures.append('a known exploited flaw on fleet equipment is not in the exploited-critical class')
less = dict(sample[0], effort='longer')
if ranking.rank([less])[0]['score'] >= ranking.rank([sample[0]])[0]['score']:
    failures.append('more effort does not lower the score')


def d(days):
    return (CLOCK + dt.timedelta(days=days)).isoformat()


def sound():
    r = copy.deepcopy(BASE)
    r['deviations'] = [{'id': 'DEV-2099-001', 'date': d(-3), 'item': 'VULN-506', 'ranked': 4, 'worked_instead_of': 'VULN-502',
                        'direction': 'up', 'scope': 'within-team', 'reason': 'The fleet window opened first', 'approved_by': 'ISSM'}]
    return r


def recal(r, **kw):
    r['recalibrations'].append(dict({'date': d(-1), 'by': 'Jordan Ellery', 'deviations_read': 1, 'exploited_read': [],
                                     'finding': 'No weight was overridden consistently', 'changes': []}, **kw))


def dev(r, **kw):
    r['deviations'][0].update(kw)


CASES = {
    'a VPMP tier the model does not score': (lambda r: r['model']['vpmp_tier_score'].pop('60-day'), 'the VPMP has'),
    'a faster tier scored below a slower one': (lambda r: r['model']['vpmp_tier_score'].update({'14-day': 2}), 'faster VPMP tier'),
    'a criticality rating the analysis lacks': (lambda r: r['model']['criticality_weight'].update(tier1=3), 'business impact analysis rates'),
    'a less critical rating weighted higher': (lambda r: r['model']['criticality_weight'].update(administrative=5), 'more critical rating'),
    'tolerance weights falling': (lambda r: r['model']['tolerance_weight'].update(never=0.5), 'tolerance weights'),
    'an effort factor below 1': (lambda r: r['model']['effort_factor'].update({'under-a-day': 0.5}), 'effort factors'),
    'classes out of order': (lambda r: r['model']['classes'].reverse(), 'classes must run'),
    'a deviation with no reason': (lambda r: dev(r, reason=''), 'missing its reason'),
    'a cross-team deviation the ISSM approved': (lambda r: dev(r, scope='cross-team'), 'approved by the steering committee'),
    'a committee approval with no log item': (lambda r: dev(r, scope='cross-team', approved_by='steering committee', ref='GOV-1999-001'), 'steering committee log'),
    'a rebaseline of a missing POA&M item': (lambda r: dev(r, poam_rebaseline='POAM-1999-001'), 'POA&M lacks'),
    'a deviation after the clock': (lambda r: dev(r, date=d(2)), 'demo clock'),
    'a change without a version bump': (lambda r: recal(r, changes=[{'field': 'effort_factor.longer', 'from': 2, 'to': 2.5}], reranked=True), 'raises the model version'),
    'a recalibration missing what it read': (lambda r: recal(r, exploited_read=None), 'missing its exploited_read'),
    'a recalibration overdue': (lambda r: r['recalibrations'].clear() or r['recalibration'].update(first_due=d(-1)), 'not recorded'),
    # The real register's 2029-03-26 recalibration would cover these dates, so the case drops it.
    'three deviations one way with no recalibration': (lambda r: r['recalibrations'].clear() or r['deviations'].extend(
        dict(r['deviations'][0], id=f'DEV-2099-00{i}', date=d(-40 - i)) for i in (2, 3)) or dev(r, date=d(-45)), 'no recalibration within 30 days'),
}


def run(r):
    p = os.path.join(TMP, 'ranking.yaml')
    with open(p, 'w', encoding='utf-8') as f:
        yaml.safe_dump(r, f, sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, cwd=ROOT)


try:
    if run(BASE).returncode != 0:
        failures.append('the committed model fails the check')
    res = run(sound())
    if res.returncode != 0:
        failures.append(f'the sound sample fails: {res.stdout.strip()}')
    for name, (break_it, expect) in CASES.items():
        r = sound()
        break_it(r)
        res = run(r)
        if res.returncode == 0 or expect not in res.stdout:
            failures.append(f'{name}: not rejected as expected ({res.stdout.strip()[:200]})')
finally:
    shutil.rmtree(TMP, ignore_errors=True)

if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'the sample ranks as the charter says, and check_ranking.py rejects all {len(CASES)} broken copies')
