"""Prove backlog.py refuses a threat model ledger that leaves accepted findings unconverted.

Each case copies the threat model folder and the clock into a temporary root, edits the
Confluence model's risk tracking, and expects backlog.py --check to fail. The real
ledger must pass.
Run from the repository root: python tools/threat-models/test_backlog.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TRK = os.path.join('threat-models', 'models', 'modular-apps-repo', 'confluence', '08-risk-tracking.yml')
CASES = {
    'a Medium finding left in the model': ("""  mixed-targets-on-shared-runtime@pool-plat-prod-apps:
    status: in-progress""", """  mixed-targets-on-shared-runtime@pool-plat-prod-apps-renamed:
    status: in-progress"""),
    'a remediation with no owner': ('Owner: Platform Team. Due: 2028-12-26. Pin the Platform Prod ingress', 'Due: 2028-12-26. Pin the Platform Prod ingress'),
    'a remediation owned by no KESTREL team': ('Owner: Security Team. Due: 2028-12-26. Name Confluence', 'Owner: someone. Due: 2028-12-26. Name Confluence'),
    'a remediation with no due date': ('Owner: Platform Team. Due: 2028-12-26. Move Confluence', 'Owner: Platform Team. Move Confluence'),
    'a Medium item due in a year': ('Owner: Platform Team. Due: 2028-12-26. Move Confluence', 'Owner: Platform Team. Due: 2029-06-30. Move Confluence'),
    # No Confluence finding is accepted since ACC-2028-002 expired, so the case accepts one
    # again under its acceptance and leaves the expiration out.
    'an acceptance with no expiration': ('    status: in-progress\n    justification: >\n      Owner: Platform Team. Due: 2030-04-30. Bind',
                                         '    status: accepted\n    justification: >\n      Accepted under ACC-2028-002. Bind'),
    'one ticket for two owners': ('ticket: PLAT-1242', 'ticket: PLAT-1241'),
    'a finding tracked as unchecked': ("""  unchecked-deployment@gitlab-runners-plat-prod:
    status: in-progress""", """  unchecked-deployment@gitlab-runners-plat-prod:
    status: unchecked"""),
}


def run(edit):
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(os.path.join(ROOT, 'threat-models'), os.path.join(d, 'threat-models'))
        os.makedirs(os.path.join(d, 'tools'))
        shutil.copy(os.path.join(ROOT, 'tools', 'clock.json'), os.path.join(d, 'tools', 'clock.json'))
        if edit:
            p = os.path.join(d, TRK)
            t = open(p, encoding='utf-8').read().replace('\r\n', '\n')
            assert t.count(edit[0]) >= 1, f'the case no longer matches the ledger: {edit[0]!r}'
            open(p, 'w', encoding='utf-8').write(t.replace(edit[0], edit[1], 1))
        return subprocess.run([sys.executable, os.path.join(HERE, 'backlog.py'), '--check', '--root', d], capture_output=True, text=True)


failed = []
r = run(None)
print(f"{'accepted' if r.returncode == 0 else 'REFUSED'}: the real ledger")
if r.returncode:
    print(r.stdout, r.stderr)
    failed.append('the real ledger')
for name, edit in CASES.items():
    r = run(edit)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    failed += [] if r.returncode else [name]
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'The real ledger passes, and {len(CASES)} broken ledgers are rejected')
