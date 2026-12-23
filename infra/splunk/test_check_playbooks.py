"""Prove check_playbooks.py rejects playbook registers that break its rules. RS-3.1.1 to
RS-3.1.3.

Each case copies the register and the IRP into a temporary folder outside the repository,
edits one, and runs the check on the copies.
Run from the repository root: python infra/splunk/test_check_playbooks.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_playbooks.py')
IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
CASES = {
    'steps out of the runbook order': ('reg', 'steps: [incident-enrich, disk-snapshot, workload-quarantine, dfc-alert-state]', 'steps: [incident-enrich, workload-quarantine, disk-snapshot, dfc-alert-state]'),
    'a runbook with SOAR steps and no playbook': ('reg', '  - { id: PB-AR-09, runbook: AR-09, version: 1, irp_version: "1.11", steps: [identity-suspend] }\n', ''),
    'a playbook behind its runbook': ('reg', '{ id: PB-CR-02, runbook: CR-02, version: 1, irp_version: "1.11"', '{ id: PB-CR-02, runbook: CR-02, version: 1, irp_version: "1.3"'),
    'a duplicate playbook ID': ('reg', '{ id: PB-CR-05,', '{ id: PB-CR-04,'),
    'a step the catalog lacks': ('reg', 'steps: [incident-enrich, evidence-collect, host-isolate]', 'steps: [incident-enrich, evidence-collect, host-wipe]'),
    'an action under a different IRP row': ('reg', '  identity-suspend: { platform: entra, irp_row: Suspend a workload or AI agent identity,', '  identity-suspend: { platform: entra, irp_row: "Enrich an alert, open a ticket, or send a notification",'),
    'an action calling a platform with no identity': ('reg', '  workload-quarantine: { platform: panorama,', '  workload-quarantine: { platform: fortinet,'),
    'an identity holding a tenant-wide write': ('reg', 'permissions: [User.Read.All, User.RevokeSessions.All, Application.ReadWrite.OwnedBy,', 'permissions: [User.Read.All, User.ReadWrite.All, User.RevokeSessions.All, Application.ReadWrite.OwnedBy,'),
    'an identity holding what it left out': ('reg', '    permissions: [Machine.Read.All, Machine.Isolate]\n', '    permissions: [Machine.Read.All, Machine.Isolate, Machine.Offboard]\n'),
    'a disruptive action with no guard': ('reg', ', guard: infra/response/workload_guard.py }', ' }'),
    'a high class that runs unattended': ('reg', '    high: { runs: approval }\n', '    high: { runs: unattended }\n'),
    'a slower severity 1 approval': ('reg', '  deadline_minutes: {1: 15, 2: 60, 3: 60, 4: 60}\n', '  deadline_minutes: {1: 30, 2: 60, 3: 60, 4: 60}\n'),
    'an undecided action that runs anyway': ('reg', '  on_timeout: held\n', '  on_timeout: run\n'),
    'a CSSP review with no detection': ('reg', '    review_detection: CSSP containment run not reviewed by the next business day\n', '    review_detection: CSSP run review\n'),
    'a write-back without its approver': ('reg', 'run_by, decision, approver, result,', 'run_by, decision, result,'),
    'a repository the role cannot reach': ('reg', '  repository: kestrel-containment\n', '  repository: kestrel-everything\n'),
    'a group without the operator role': ('reg', '  run_by: [KESTREL Containment Operators, KESTREL CSSP Containment Operators]\n', '  run_by: [KESTREL Containment Operators, KESTREL Security Readers]\n'),
    'an IRP that lets an approval wait longer': ('irp', 'within 15 minutes for severity 1 and within 1 hour otherwise', 'within 30 minutes for severity 1 and within 1 hour otherwise'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    paths = {'reg': os.path.join(tmp, 'playbooks.yaml'), 'irp': os.path.join(tmp, 'irp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'playbooks.yaml'), paths['reg'])
        shutil.copyfile(IRP, paths['irp'])

    def run():
        return subprocess.run([sys.executable, CHECK, paths['reg'], paths['irp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        assert text.count(old) == 1, f'{name}: the case no longer matches {which}'
        open(paths[which], 'w', encoding='utf-8', newline='').write(text.replace(old, new))
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
