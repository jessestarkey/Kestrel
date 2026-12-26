"""Prove check.py rejects a register that breaks one of its rules.

Each case edits a copy of suppliers.yaml, or of the shared application inventory for the
product registration cases, and runs the check on the copies.
Run from the repository root: python tools/suppliers/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ORIG = open(os.path.join(HERE, 'suppliers.yaml'), encoding='utf-8').read()
APPS = open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8').read()
CASES = {
    'a contract no one holds': ('    contracts: [C30]\n', '    contracts: []\n'),
    'a contract the plan lacks': ('    contracts: [C33]\n', '    contracts: [C33, C99]\n'),
    'a tier below what its reach gives': ('    reach: [keys]\n    tier: 1\n    foci: Headquartered in Sweden', '    reach: [keys]\n    tier: 2\n    foci: Headquartered in Sweden'),
    'an unknown reach': ('    reach: [encrypted traffic]\n', '    reach: [carrier traffic]\n'),
    'an award before assessment': ('    awarded: null\n    next_reassessment: 2030-10-31\n', '    awarded: 2027-10-30\n    next_reassessment: 2030-10-31\n'),
    'a reassessment with no recheck': ('      - {assessment: 2028-01-15, sprs: 110, sprs_checked: 2028-01-13, exclusions_checked: 2028-01-13}\n', ''),
    'a recheck after its reassessment': ('{assessment: 2027-10-04, sprs: 110, sprs_checked: 2027-10-01, exclusions_checked: 2027-10-01}', '{assessment: 2027-10-04, sprs: 110, sprs_checked: 2027-10-01, exclusions_checked: 2027-10-09}'),
    'an award with no SPRS check': ('checks: {sprs: 104, sprs_checked: 2027-09-17, exclusions_checked: 2027-09-17}', 'checks: {sprs: 104, exclusions_checked: 2027-09-17}'),
    'an award under do not award': ('    decision: proceed\n    awarded: 2027-12-20\n', '    decision: do not award\n    awarded: 2027-12-20\n'),
    'an open finding past due and not escalated': ('        due: 2030-03-31\n        state: open\n        # Escalated on 2030-04-01, when the due date passed with no SBOM. The steering\n        # committee decided it at SC-2030-04 under GOV-2030-031.\n        escalated: 2030-04-01\n        jira: SCRM-26\n', '        due: 2030-03-31\n        state: open\n        jira: SCRM-26\n'),
    'a Tier 1 reassessment two years out': ('    next_reassessment: 2031-05-30\n', '    next_reassessment: 2032-05-31\n'),
    'an overdue reassessment': ('    assessments: [2026-10-05, 2027-10-04, 2028-10-04, 2029-10-03]\n    rechecks:\n      - {assessment: 2027-10-04, sprs: 110, sprs_checked: 2027-10-01, exclusions_checked: 2027-10-01}\n      - {assessment: 2028-10-04, sprs: 110, sprs_checked: 2028-10-02, exclusions_checked: 2028-10-02}\n      - {assessment: 2029-10-03, sprs: 110, sprs_checked: 2029-10-01, exclusions_checked: 2029-10-01}\n    decision: proceed\n    awarded: 2026-10-30\n    next_reassessment: 2030-10-03\n',
                                '    assessments: [2026-10-05]\n    decision: proceed\n    awarded: 2026-10-30\n    next_reassessment: 2027-10-05\n'),
    'a past-due finding not escalated': ('        escalated: 2029-10-01\n        jira: SCRM-25\n', '        jira: SCRM-25\n'),
    'an escalation with no decision': ("        decision: The steering committee kept the award and required each firmware image's hash to be checked against the manufacturer's signed release list at receipt, until the SBOM arrives with the 2028 block.\n", ''),
    'a finding with no Jira key': ('        jira: SCRM-15\n', ''),
}
APP_CASES = {
    'a COTS intake record not registered': ('    intake: artifactory.yaml\n', '    intake: null\n'),
    'a product whose supplier is not awarded': ('    supplier: pomerium\n', '    supplier: contrast\n'),
    'open source with no catalog entry': ('    catalog: infra/artifactory/repositories.yaml\n', ''),
    'a version the code does not pin': ("    version: '10.2.22'\n", "    version: '10.3'\n"),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'suppliers.yaml')
    apps = os.path.join(tmp, 'applications.yaml')
    for name, (old, new) in list(CASES.items()) + list(APP_CASES.items()):
        src = APPS if name in APP_CASES else ORIG
        assert src.count(old) == 1, f'{name}: the case no longer matches its file'
        open(path, 'w', encoding='utf-8').write(ORIG if name in APP_CASES else ORIG.replace(old, new))
        open(apps, 'w', encoding='utf-8').write(APPS.replace(old, new) if name in APP_CASES else APPS)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path, apps], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES) + len(APP_CASES)} broken registers rejected')
