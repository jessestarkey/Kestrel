"""Prove check_coverage.py rejects a coverage statement that breaks its rules.

Each case edits a copy of coverage.yaml and runs the check on the copy. Review dates are
built from the demo clock, so no case goes stale as it moves.
Run from the repository root: python infra/detection/test_check_coverage.py
"""
import datetime, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
with open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8', newline='') as f:
    TEXT = f.read().replace('\r\n', '\n')
REVIEW = '    - { date: DATE-PENDING, '


def dated(days):
    return f'    - {{ date: {(CLOCK + datetime.timedelta(days=days)).isoformat()}, '


CASES = {
    # name: ((old, new), whether the check should accept it)
    'a technique a threat model names left out': (('  T1610: {', '  T9610: {'), False),
    'a covered technique that names nothing': (('  T1498: { status: covered, by: [Flood from outside at the hub firewalls, Application flood ceiling reached at the edge]', '  T1498: { status: covered, by: []'), False),
    'a detection that does not exist': (('by: [defender-endpoint, Exploit protection stopped a process]', 'by: [defender-endpoint, Exploit stopped]'), False),
    'a native service that does not exist': (('  T1609: { status: partial, by: [defender-containers]', '  T1609: { status: partial, by: [defender-kubernetes]'), False),
    'an uncovered technique with no expectation': (('  AML.T0015: { status: uncovered, by: [], basis: asserted, until: The AI detection rules over serving records, from Phase 3 }', '  AML.T0015: { status: uncovered, by: [], basis: asserted }'), False),
    'an unknown status': (('  T1083: { status: partial', '  T1083: { status: likely'), False),
    'a demonstrated technique with no record': (('  T1040: { status: partial, by: [defender-endpoint], basis: asserted }', '  T1040: { status: partial, by: [defender-endpoint], basis: demonstrated }'), False),
    'review counts that do not match the list': (('covered: 15, partial: 25', 'covered: 16, partial: 24'), False),
    'a review dated ahead of the clock': ((REVIEW, dated(5)), False),
    'a review more than a quarter old': ((REVIEW, dated(-120)), False),
    'a review dated last month': ((REVIEW, dated(-30)), True),
    'a review cadence other than quarterly': (('  cadence: quarterly\n', '  cadence: yearly\n'), False),
}

failed = []
for name, ((old, new), accept) in CASES.items():
    assert TEXT.count(old) == 1, f'{name}: the case no longer matches coverage.yaml'
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'coverage.yaml')
        with open(p, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(TEXT.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_coverage.py'), p], capture_output=True, text=True, cwd=ROOT)
    ok = (r.returncode == 0) == accept
    print(f"{'ok' if ok else 'WRONG'}: {name} ({'accepted' if r.returncode == 0 else 'rejected'})")
    if not ok:
        failed.append(name + ': ' + r.stdout.strip())
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_coverage.py')], capture_output=True, text=True, cwd=ROOT)
if r.returncode:
    failed.append('the sound copy: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} cases decided as the rules require, and the sound copy accepted')
