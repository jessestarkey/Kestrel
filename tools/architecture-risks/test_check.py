"""Prove check.py rejects a broken architecture risk register.

Each case edits a copy of the register, in a temporary folder outside the repository,
and expects the check to fail.
Run from the repository root: python tools/architecture-risks/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REG = open(os.path.join(HERE, 'register.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
CASES = {
    'an accepted finding left out': ('  - id: ARK-2028-002\n    threat_model: TM-001\n    finding: missing-token-binding@entra-id\n', '  - id: ARK-2028-002\n    threat_model: TM-001\n    finding: missing-token-binding@entra-id-other\n'),
    'a duplicated ID': ('  - id: ARK-2028-003\n', '  - id: ARK-2028-001\n'),
    'an unknown disposition': ('    disposition: accepted\n    acceptance: ACC-2028-002', '    disposition: tolerated\n    acceptance: ACC-2028-002'),
    'a model that does not exist': ('    threat_model: TM-001\n    finding: undocumented', '    threat_model: TM-099\n    finding: undocumented'),
    'the wrong component': ('    component: agw-dmz-edge\n', '    component: confluence\n'),
    'the acceptance of another finding': ('    acceptance: ACC-2028-003\n', '    acceptance: ACC-2028-001\n'),
    "an owner other than the acceptance's": ('    acceptance: ACC-2028-003\n    owner: Security Team\n', '    acceptance: ACC-2028-003\n    owner: Platform Team\n'),
    'compensating measures restated rather than read': ('    acceptance: ACC-2028-002\n    owner: Platform Team\n    rationale: Confluence cannot bind its session to the device until token binding arrives in Phase 2\n    compensating: from the acceptance\n', '    acceptance: ACC-2028-002\n    owner: Platform Team\n    rationale: Confluence cannot bind its session to the device until token binding arrives in Phase 2\n    compensating: [Session limits]\n'),
    "a review after the acceptance's expiry": ('    review_by: 2028-09-30\n', '    review_by: 2029-06-30\n'),
    'no review date': ('    review_by: 2029-02-15\n    opened: 2028-03-27\n    closed: null\n\n  - id: ARK-2028-002', '    opened: 2028-03-27\n    closed: null\n\n  - id: ARK-2028-002'),
    'a closed entry with no reason': ('    review_by: 2028-09-30\n    opened: 2028-03-27\n    closed: null\n', '    review_by: 2028-09-30\n    opened: 2028-03-27\n    closed: { date: 2028-09-01 }\n'),
    'a deferred entry with an acceptance': ('    disposition: accepted\n    acceptance: ACC-2028-003', '    disposition: deferred\n    acceptance: ACC-2028-003'),
}


def run(text):
    tmp = tempfile.mkdtemp()
    try:
        p = os.path.join(tmp, 'register.yaml')
        open(p, 'w', encoding='utf-8').write(text)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), p], capture_output=True, text=True)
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
