"""Prove check_architecture.py rejects broken design risks in the risk register.

Each case edits a copy of the register, in a temporary folder outside the repository,
and expects the check to fail.
Run from the repository root: python tools/risk/test_check_architecture.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'register.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'an accepted finding left out': ('    finding: missing-token-binding@entra-id\n', '    finding: missing-token-binding@entra-id-other\n'),
    'an unknown disposition': ('      component: entra-id\n      disposition: deferred\n', '      component: entra-id\n      disposition: tolerated\n'),
    'a model that does not exist': ('      threat_model: TM-001\n      finding: undocumented', '      threat_model: TM-099\n      finding: undocumented'),
    'the wrong component': ('      component: agw-dmz-edge\n', '      component: confluence\n'),
    'the acceptance of another finding': ('    acceptance: ACC-2028-003\n    architecture:\n', '    acceptance: ACC-2028-001\n    architecture:\n'),
    'compensating measures restated rather than read': (
        '      component: agw-dmz-edge\n      disposition: accepted\n      compensating: from the acceptance\n',
        '      component: agw-dmz-edge\n      disposition: accepted\n      compensating: [Approval in the playbook]\n'),
    # No accepted design risk is open, so the case reopens the closed one with a review
    # date past its acceptance's expiry of 2028-09-30.
    "a review after the acceptance's expiry": ('      compensating: from the acceptance\n    opened: 2028-09-28\n    review_date: 2028-09-30\n    status: closed\n',
                                             '      compensating: from the acceptance\n    opened: 2028-09-28\n    review_date: 2028-12-31\n    status: accepted\n'),
    'a deferred risk with no compensating measures': ('      component: entra-id\n      disposition: deferred\n      compensating:\n',
                                                      '      component: entra-id\n      disposition: deferred\n      compensating: from the acceptance\n      unused:\n'),
    'a deferred risk with an acceptance': ('      component: agw-dmz-edge\n      disposition: accepted\n', '      component: agw-dmz-edge\n      disposition: deferred\n'),
    'a design risk entered through another route': ('    source: { route: architecture-risk, ref: TM-001 entra-id }', '    source: { route: risk-acceptance, ref: ACC-2028-002 }'),
    'an entry on the route with no architecture block': (
        '    architecture:\n      threat_model: TM-001\n      finding: undocumented-containment-disposition@agw-dmz-edge\n      component: agw-dmz-edge\n      disposition: accepted\n      compensating: from the acceptance\n',
        ''),
}


def run(text):
    tmp = tempfile.mkdtemp()
    try:
        p = os.path.join(tmp, 'register.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_architecture.py'), p], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


r = run(REG)
if r.returncode:
    sys.exit(f'the sound register failed the check:\n{r.stdout}')
failed = []
for name, (old, new) in CASES.items():
    assert REG.count(old) == 1, f'{name}: the case no longer matches the register'
    r = run(REG.replace(old, new))
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
