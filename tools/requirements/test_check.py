"""Prove check.py passes the requirement set and rejects each broken copy for its own reason.

Each case edits a parsed copy of requirements.yaml and writes it to a temporary file. The
baseline digest is then reset to the edited set, except in the cases that test the
digest itself, so each copy fails only on the rule the case names.
Run from the repository root: python tools/requirements/test_check.py
"""
import copy, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reqs as R  # noqa: E402

CHECK = os.path.join(HERE, 'check.py')
BASE = R.load()


def req(d, i):
    return next(r for r in d['requirements'] if r['id'] == i)


def drop_requirement(d):
    # IA-11 rests on APR-003 alone.
    d['requirements'] = [r for r in d['requirements'] if r['id'] != 'APR-003']


def withdraw_without_change(d):
    req(d, 'APR-024').update(status='withdrawn', reason='Notional')


def unknown_section(d):
    req(d, 'APR-001')['asvs'].append('V99.1')


def unallocated_control(d):
    req(d, 'APR-001')['controls'].append('PM-1')


def control_outside_set(d):
    d['allocation'].append({'control': 'SI-8', 'why': 'Notional'})
    req(d, 'APR-001')['controls'].append('SI-8')


def uncovered_abuse_case(d):
    # The Confluence model's V2.3 abuse case rests on APR-007 and APR-024.
    for i in ('APR-007', 'APR-024'):
        req(d, i)['asvs'] = [s for s in req(d, i)['asvs'] if s != 'V2.3']


def unlisted_control_case(d):
    del d['threats']['controls']['CM-7']


def unlisted_category(d):
    del d['threats']['categories']['sql-nosql-injection']


def unknown_outcome(d):
    d['threats']['categories']['path-traversal'] = {'outcome': 'XX-9.9', 'why': 'Notional'}


def withdrawn_mitigation(d):
    d['threats']['categories']['path-traversal'] = {'requirements': ['APR-999']}


def duplicate_id(d):
    req(d, 'APR-002')['id'] = 'APR-001'


def unapproved_change(d):
    req(d, 'APR-008')['statement'] = 'A session ends after 60 minutes idle.'


def change_without_approver(d):
    req(d, 'APR-008')['statement'] = 'A session ends after 10 minutes idle and 8 hours in all.'
    d['changes'] = [{'version': '1.1', 'date': '2028-04-01', 'summary': 'Notional', 'digest': R.digest(d['requirements'])}]


CASES = {
    'a control left with no requirement': (drop_requirement, 'no active requirement stands behind it'),
    'a withdrawal no change records': (withdraw_without_change, 'recorded change that withdrew it'),
    'an ASVS section the library does not hold': (unknown_section, 'is not a section of ASVS 5.0'),
    'a control not allocated to applications': (unallocated_control, 'is not allocated to applications'),
    'a control outside the approved set': (control_outside_set, 'is not in the approved control set'),
    'an abuse case no requirement cites': (uncovered_abuse_case, 'has no active requirement citing V2.3'),
    'a control-keyed abuse case not listed': (unlisted_control_case, 'is not listed under threats.controls'),
    'a High gate category not listed': (unlisted_category, 'sql-nosql-injection has no requirement'),
    'an outcome the SADD does not have': (unknown_outcome, 'which must be a SADD outcome'),
    'a mitigation by a missing requirement': (withdrawn_mitigation, 'is not an active requirement'),
    'a duplicate number': (duplicate_id, 'needs a unique number'),
    'a change with no recorded approval': (unapproved_change, 'differs from its latest approved digest'),
    'a change with no approver': (change_without_approver, 'names its summary, approver'),
}
KEEP_DIGEST = {'a change with no recorded approval', 'a change with no approver'}


def run(d):
    import yaml
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8') as f:
        yaml.safe_dump(d, f, sort_keys=False, allow_unicode=True)
    try:
        return subprocess.run([sys.executable, CHECK, f.name], capture_output=True, text=True)
    finally:
        os.unlink(f.name)


ok = run(copy.deepcopy(BASE))
assert ok.returncode == 0, ok.stdout + ok.stderr
failed = []
for name, (edit, expect) in CASES.items():
    d = copy.deepcopy(BASE)
    edit(d)
    if name not in KEEP_DIGEST:
        d['baseline']['digest'] = R.digest(d['requirements'])
    r = run(d)
    if r.returncode == 0 or expect not in r.stdout:
        failed.append(f'{name}: expected a failure naming "{expect}", got {r.returncode}: {r.stdout.strip()[:300]}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The requirements check passes the requirement set and rejects all {len(CASES)} broken copies')
