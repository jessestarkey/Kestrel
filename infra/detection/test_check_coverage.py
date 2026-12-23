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
# The latest review's line, whatever its date, so a case still matches once the
# coordinator dates a pending review.
REVIEW = [l for l in TEXT.split('\n') if l.startswith('    - { date: ')][-1]
REVIEW = REVIEW[:REVIEW.index(', ') + 2]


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
    'review counts that do not match the list': (('covered: 15, partial: 28', 'covered: 16, partial: 27'), False),
    'a review dated ahead of the clock': ((REVIEW, dated(5)), False),
    'a review more than a quarter old': ((REVIEW, dated(-120)), False),
    'a review dated last month': ((REVIEW, dated(-30)), True),
    'a review cadence other than quarterly': (('  cadence: quarterly\n', '  cadence: yearly\n'), False),
    # DE-1.1.3. Gaps are matched by their ID, never by a pending date.
    'an uncovered technique in no open gap': (('    techniques: [T1552.005]\n', '    techniques: [AML.T0015]\n'), False),
    'a technique in two open gaps': (('    techniques: [AML.T0070, AML.T0071]\n', '    techniques: [AML.T0070, AML.T0071, AML.T0015]\n'), False),
    'a gap with an unknown closure': (('  - id: GAP-05\n    techniques: [AML.T0015, AML.T0043, AML.T0077]\n    owner: Security Team, with the ML Team\n    closure: custom-rule\n',
                                       '  - id: GAP-05\n    techniques: [AML.T0015, AML.T0043, AML.T0077]\n    owner: Security Team, with the ML Team\n    closure: wait\n'), False),
    'a gap owned by no KESTREL team': (('  - id: GAP-06\n    techniques: [AML.T0070, AML.T0071]\n    owner: Security Team, with the Data Team\n',
                                         '  - id: GAP-06\n    techniques: [AML.T0070, AML.T0071]\n    owner: The vendor\n'), False),
    'a new-product gap naming a service that is on': (('    product: defender-ai\n', '    product: defender-containers\n'), False),
    'an acceptance with no risk register entry': (('    closure: telemetry-source\n', '    closure: acceptance\n    risk: RISK-2099-999\n'), False),
    'an open gap already past due': (('    due: 2029-12-31\n', '    due: 2001-01-01\n'), False),
    'a closed gap whose technique is still uncovered': (('  AML.T0040: { status: partial, by: [AI gateway calls from unadmitted principals or a team throttled across principals], basis: asserted }',
                                                         '  AML.T0040: { status: uncovered, by: [], basis: asserted, until: GAP-08 }'), False),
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
# DE-1.1.5. The dashboard, edited in a copy and passed as the second argument.
DASH = open(os.path.join(ROOT, 'infra', 'splunk', 'dashboards', 'detection-coverage.yaml'), encoding='utf-8').read()
DASH_CASES = {
    'a dashboard panel that reads another source': ('        | inputlookup kestrel_detection_coverage where basis="demonstrated"\n', '        | inputlookup kestrel_risks\n'),
    'a dashboard that hides the emulation record': ('        | table framework technique status detections basis validated_by gap\n', '        | table framework technique status detections gap\n'),
}
for name, (old, new) in DASH_CASES.items():
    assert DASH.count(old) == 1, f'{name}: the case no longer matches the dashboard'
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'dash.yaml')
        open(p, 'w', encoding='utf-8').write(DASH.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_coverage.py'), os.path.join(HERE, 'coverage.yaml'), p],
                           capture_output=True, text=True, cwd=ROOT)
    print(f"{'ok' if r.returncode else 'WRONG'}: {name} ({'rejected' if r.returncode else 'accepted'})")
    if not r.returncode:
        failed.append(name)

if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES) + len(DASH_CASES)} cases decided as the rules require, and the sound copy accepted')
