"""Prove account containment decides its targets right, and that its check rejects broken
copies of the register, the playbooks, the IRP, and the inventory. RS-3.2.2.

Run from the repository root: python infra/response/test_account_containment.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import account_containment as ac  # noqa: E402

failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


INC = 'INC-2099-0042'
ACCTS = [
    {'sam': 'ana.silva', 'upn': 'ana.silva@kestrel.mil', 'dod_id': '1000000001', 'enabled': True, 'tier0': False, 'info': None},
    {'sam': 't1-ana.silva', 'upn': 't1-ana.silva@kestrel.mil', 'dod_id': '1000000001', 'enabled': True, 'tier0': False, 'info': None},
    {'sam': 't0-ana.silva', 'upn': 't0-ana.silva@kestrel.mil', 'dod_id': '1000000001', 'enabled': True, 'tier0': True, 'info': None},
    {'sam': 'sam.whitaker', 'upn': 'sam.whitaker@kestrel.mil', 'dod_id': '1000000002', 'enabled': False, 'tier0': False, 'info': None},
    {'sam': 'lee.park', 'upn': 'lee.park@kestrel.mil', 'dod_id': '1000000003', 'enabled': False, 'tier0': False, 'info': f'Contained under {INC}'},
    {'sam': 'kim.ortiz', 'upn': 'kim.ortiz@kestrel.mil', 'dod_id': '1000000004', 'enabled': False, 'tier0': False, 'info': 'Contained under INC-2099-0007'},
]
REL = {'by': 'Priya Raman', 'eradication_confirmed': True}


def run(req):
    return ac.decide({'request': req, 'accounts': ACCTS})


r = run({'mode': 'disable', 'scope': 'account', 'account': 'ana.silva', 'incident': INC})
expect('a compromised account is disabled alone', [x['sam'] for x in r.get('disable', [])] == ['ana.silva'])
expect('the disabled account is marked with its incident', r['disable'][0]['marker'] == f'Contained under {INC}')
r = run({'mode': 'disable', 'scope': 'person', 'account': 'ana.silva', 'incident': INC})
expect('a significant-risk holder loses every account but Tier 0', [x['sam'] for x in r.get('disable', [])] == ['ana.silva', 't1-ana.silva'])
expect('their Tier 0 account becomes a task', [x['sam'] for x in r.get('tier0', [])] == ['t0-ana.silva'])
r = run({'mode': 'disable', 'scope': 'account', 'account': 'sam.whitaker', 'incident': INC})
expect('an account already disabled still has its sessions revoked', r.get('cloud') == ['sam.whitaker@kestrel.mil'] and not r['disable'])
r = run({'mode': 'reinstate', 'scope': 'account', 'account': 'lee.park', 'incident': INC, 'release': REL})
expect("an account this incident disabled is re-enabled on release", [x['sam'] for x in r.get('reinstate', [])] == ['lee.park'])
r = run({'mode': 'reinstate', 'scope': 'account', 'account': 'kim.ortiz', 'incident': INC, 'release': REL})
expect("another incident's containment is not undone", not r.get('reinstate') and r.get('skipped'))
for name, req in {
    'reinstatement before eradication': {'mode': 'reinstate', 'scope': 'account', 'account': 'lee.park', 'incident': INC, 'release': {'by': 'Priya Raman'}},
    'reinstatement with no release': {'mode': 'reinstate', 'scope': 'account', 'account': 'lee.park', 'incident': INC},
    'a significant-risk reinstatement without the PSO': {'mode': 'reinstate', 'scope': 'person', 'account': 'lee.park', 'incident': INC, 'release': REL},
    'an incident key of the old form': {'mode': 'disable', 'scope': 'account', 'account': 'ana.silva', 'incident': 'IR-2099-0042'},
    'an account the directory lacks': {'mode': 'disable', 'scope': 'account', 'account': 'nobody', 'incident': INC},
    'a mode the job does not take': {'mode': 'delete', 'scope': 'account', 'account': 'ana.silva', 'incident': INC},
}.items():
    expect(f'refused: {name}', 'refused' in run(req))

CHECK = os.path.join(HERE, 'check_account_containment.py')
SRC = {'reg': os.path.join(HERE, 'account-containment.yaml'), 'pb': os.path.join(ROOT, 'infra', 'splunk', 'playbooks.yaml'),
       'irp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'),
       'inv': os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml')}
CASES = {
    'a person scope on the compromised trigger': ('reg', '    scope: account\n    playbook: PB-ACCOUNT-CONTAIN\n', '    scope: person\n    playbook: PB-ACCOUNT-CONTAIN\n'),
    'a defined period over an hour': ('reg', 'disable_within_minutes: 60\n', 'disable_within_minutes: 240\n'),
    'a Tier 0 task due later': ('reg', '  within_minutes: 60\n', '  within_minutes: 480\n'),
    'a containment action with no reversal': ('reg', '    privilege-strip: Not reversed by the playbook.', '    privilege-kept: Not reversed by the playbook.'),
    'a reinstatement with no owner': ('reg', '  owner: IT Operations\n', '  owner: ""\n'),
    'sessions revoked before the account is disabled': ('pb', 'scope: account, steps: [incident-enrich, account-disable, session-revoke, privilege-strip]', 'scope: account, steps: [incident-enrich, session-revoke, account-disable, privilege-strip]'),
    'a person playbook that skips the memberships': ('pb', 'scope: person, steps: [incident-enrich, account-disable, session-revoke, privilege-strip]', 'scope: person, steps: [incident-enrich, account-disable, session-revoke]'),
    'an identity that could grant a membership': ('pb', 'PrivilegedEligibilitySchedule.Remove.AzureADGroup, PrivilegedAssignmentSchedule.Remove.AzureADGroup]', 'PrivilegedEligibilitySchedule.ReadWrite.AzureADGroup, PrivilegedAssignmentSchedule.Remove.AzureADGroup]'),
    'a SOAR account that runs any job template': ('pb', '    roles: [Execute on the contain-account job template]\n', '    roles: [Execute on every job template]\n'),
    'an IRP that drops the hour': ('irp', 'The account is disabled within 1 hour of the determination', 'The account is disabled promptly after the determination'),
    'a SOAR identity missing from the inventory': ('inv', '  - name: KESTREL SOAR Quarantine\n', '  - name: KESTREL Panorama Quarantine\n'),
}
tmp = tempfile.mkdtemp()
try:
    paths = {k: os.path.join(tmp, os.path.basename(v)) for k, v in SRC.items()}

    def reset():
        for k, v in SRC.items():
            text = open(v, encoding='utf-8', newline='').read().replace('\r\n', '\n')
            open(paths[k], 'w', encoding='utf-8', newline='').write(text)

    def check():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['pb'], paths['irp'], paths['inv']], capture_output=True, text=True)

    reset()
    r = check()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout + r.stderr)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        expect(f'check rejects {name}', check().returncode != 0)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f"Account containment decisions right, and {len(CASES)} broken copies rejected")
