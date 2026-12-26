"""Prove check.py accepts the committed schedule and findings and rejects broken copies.

The finding register is empty today, so the sound sample adds four findings, one in each
disposition, dated from the demo clock. Each case breaks the schedule or the sample one
way. Copies are written outside the repository.
Run from the repository root: python infra/compliance/test_check.py
"""
import copy, datetime as dt, json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
SCH = yaml.safe_load(open(os.path.join(HERE, 'schedule.yaml'), encoding='utf-8'))
POAM = next(i['id'] for i in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8'))['items'] if i['status'] != 'Completed')
# The sample's accepted finding needs a granted acceptance. The register may hold none on
# a given day, so the check reads a copy in which the first entry is granted.
ACCS = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'acceptances.yaml'), encoding='utf-8'))
ACC = ACCS['acceptances'][0]['id']
ACCS['acceptances'][0]['status'] = 'granted'
WAIVER = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'policy', 'hardening', 'waivers.yaml'), encoding='utf-8'))['waivers']
TMP = tempfile.mkdtemp()


def t(days):
    return f'{CLOCK + dt.timedelta(days=days)}T04:00:00Z'


def base(i, **kw):
    return dict({'id': f'CF-2028-00{i}', 'asset': 'dc-app-01', 'surface': 'hosts', 'baseline': 'xccdf_mil.kestrel_profile_rhel9_stig 0.1.82',
                 'rule': f'rule-{i}', 'severity': 'medium', 'owner_team': 'Platform Team', 'first_seen': t(-20)}, **kw)


FINDINGS = [
    base(1, disposition='open', poam=POAM),
    base(2, disposition='fixed', fixed={'date': str(CLOCK - dt.timedelta(days=10)), 'verified_by': 'Priya Raman', 'method': 'rescan'}),
    base(3, disposition='accepted', acceptance=ACC),
    base(4, disposition='open', first_seen=t(-1), severity='low'),
]
if WAIVER:
    FINDINGS.append(base(5, disposition='deviated', deviation_ref=f"hardening-waivers:{WAIVER[0]['id']}"))


def surf(s, sid):
    return next(x for x in s['surfaces'] if x['id'] == sid)


CASES = {
    'a frequency that differs from the ConMon': lambda s, f: surf(s, 'hosts').update(frequency='Every 14 days'),
    'a ConMon row with no surface': lambda s, f: s['surfaces'].remove(surf(s, 'containers')),
    'a format the schedule does not name': lambda s, f: surf(s, 'cloud').update(format='pdf-report'),
    'a query that is not in the repository': lambda s, f: surf(s, 'cloud').update(query='infra/compliance/queries/none.kql'),
    'a window shorter than the frequency': lambda s, f: surf(s, 'hosts').update(window_hours=100),
    'automated correction on the fleet': lambda s, f: surf(s, 'fleet').update(automated_correction=True),
    'a duplicate finding ID': lambda s, f: f[1].update(id=f[0]['id']),
    'a finding on a surface not in the schedule': lambda s, f: f[0].update(surface='applications'),
    'a severity the register does not rate': lambda s, f: f[0].update(severity='CAT I'),
    'an overdue finding with no POA&M item': lambda s, f: f[0].pop('poam'),
    'milestones on the finding': lambda s, f: f[0].update(milestones=[{'due': '2029-01-01'}]),
    'a fix verified by someone who is not an ISSO': lambda s, f: f[1]['fixed'].update(verified_by='Owen Pritchard'),
    'a fix verified without a rescan': lambda s, f: f[1]['fixed'].update(method='attestation'),
    'an acceptance that does not exist': lambda s, f: f[2].update(acceptance='ACC-1999-001'),
    'a deviation in no listed register': lambda s, f: f[0].update(disposition='deviated', deviation_ref='nowhere:X-1'),
    'an unknown disposition': lambda s, f: f[3].update(disposition='ignored'),
}


def run(s, f):
    a, b = os.path.join(TMP, 'schedule.yaml'), os.path.join(TMP, 'findings.yaml')
    yaml.safe_dump(s, open(a, 'w', encoding='utf-8'), sort_keys=False)
    yaml.safe_dump({'findings': f}, open(b, 'w', encoding='utf-8'), sort_keys=False)
    c = os.path.join(TMP, 'acceptances.yaml')
    yaml.safe_dump(ACCS, open(c, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
    return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), a, b, c], capture_output=True, text=True, cwd=ROOT)


try:
    for name, f in (('the committed register', []), ('the sound sample', FINDINGS)):
        r = run(copy.deepcopy(SCH), copy.deepcopy(f))
        if r.returncode:
            sys.exit(f'{name} failed the check:\n{r.stdout}')
        print(f'accepted: {name}')
    failed = []
    for name, fn in CASES.items():
        s, f = copy.deepcopy(SCH), copy.deepcopy(FINDINGS)
        fn(s, f)
        r = run(s, f)
        failed += [name] if r.returncode == 0 else []
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    if failed:
        sys.exit(f'{len(failed)} broken copies passed the check')
    print(f'{len(CASES)} broken copies rejected')
finally:
    shutil.rmtree(TMP, ignore_errors=True)
