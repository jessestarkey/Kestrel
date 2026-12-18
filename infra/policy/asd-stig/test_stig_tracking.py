"""Prove STIG Risk Tracking binds findings to the POA&M and escalates what it should.

Run from the repository root: python infra/policy/asd-stig/test_stig_tracking.py
"""
import datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stig_tracking as st  # noqa: E402

CFG = st.load(os.path.join(HERE, 'tracking.yaml'))
MAPPING = st.load(os.path.join(HERE, 'mapping.yaml'))
DEV = next(k for k, v in MAPPING['rules'].items() if v.get('status') == 'deviation')
PROJECT = 'kestrel/mt2/planning-agent'
TODAY = dt.date(2028, 10, 1)


def poam(status='Ongoing', due='2028-12-01', done=None):
    m = {'due': due, 'action': 'Fix it'}
    if done:
        m['done'] = done
    return {'id': 'POAM-2028-901', 'status': status, 'source': {'kind': 'STIG', 'ref': f'APSC-DV-002560 on {PROJECT}'}, 'milestones': [m]}


RESULTS = [{'project': PROJECT, 'release': 'v1.2.0', 'results': [
    {'stig_id': 'APSC-DV-002560', 'category': 'III', 'status': 'open', 'detail': 'x'},
    {'stig_id': DEV, 'category': 'II', 'status': 'exempt', 'detail': f"deviation {MAPPING['rules'][DEV]['decision']}, expires 2029-06-30"},
    {'stig_id': 'APSC-DV-000060', 'category': 'II', 'status': 'not_a_finding', 'detail': 'x'}]}]
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


reg = st.build(RESULTS, {'findings': [], 'closures': []}, [poam()], TODAY)
ids = {f['stig_id']: f for f in reg['findings']}
expect('open and held rules enter the register, and passing ones do not', set(ids) == {'APSC-DV-002560', DEV})
expect('an open finding is bound to the POA&M item naming it', ids['APSC-DV-002560']['poam'] == 'POAM-2028-901')
expect('a held finding names its deviation decision', ids[DEV]['deviation'] == MAPPING['rules'][DEV]['decision'])
expect('the bound register passes its check', st.check(reg, [poam()], MAPPING) == [])
expect('an open finding with no POA&M item fails', st.check(st.build(RESULTS, {}, [], TODAY), [], MAPPING) != [])
expect('a Completed item for an open finding fails', st.check(reg, [poam(status='Completed')], MAPPING) != [])
later = st.build([{**RESULTS[0], 'results': RESULTS[0]['results'][1:]}], reg, [poam()], TODAY + dt.timedelta(days=30))
expect('a finding that disappears is recorded as fixed', later['closures'] == [{'id': f'APSC-DV-002560 on {PROJECT}', 'closed': str(TODAY + dt.timedelta(days=30)), 'how': 'fixed'}])
kept = st.build(RESULTS, reg, [poam()], TODAY + dt.timedelta(days=30))
expect('a finding keeps the date it was first seen', ids['APSC-DV-002560']['first_seen'] == next(f for f in kept['findings'] if f['stig_id'] == 'APSC-DV-002560')['first_seen'])
_, esc = st.trend({'findings': []}, reg, [poam()], TODAY, CFG)
expect('a CAT III count within tolerance raises nothing', esc == [])
_, esc = st.trend({'findings': []}, reg, [poam(due='2028-09-15')], TODAY, CFG)
expect('a missed POA&M milestone is escalated', any('missed its milestone' in e for e in esc))
cat2 = {'findings': [dict(ids['APSC-DV-002560'], category='II')]}
_, esc = st.trend({'findings': []}, cat2, [poam()], TODAY, CFG)
expect('an open CAT II in a fielded release is escalated', any(e.startswith('CAT II') for e in esc))
text, _ = st.trend({'findings': []}, reg, [poam()], TODAY, CFG)
expect('the report shows each category and the finding age', 'CAT III | 0 | 1 | +1' in text and 'oldest 0' in text)
expect('the committed register passes its check', st.check(st.load(os.path.join(HERE, 'register.yaml')), st.poam_items(), MAPPING) == [])

apps = {'a': {'origin': 'first-party', 'lifecycle': 'fielded', 'repository': 'https://gitlab.kestrel.mil/kestrel/mt2/planning-agent', 'version': 'v1.2.0'},
        'b': {'origin': 'first-party', 'lifecycle': 'in development'}, 'c': {'origin': 'third-party', 'lifecycle': 'fielded'}}
expect('only fielded first-party releases are read', st.sources(apps) == ['kestrel/mt2/planning-agent v1.2.0'])

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every STIG tracking case passed')
