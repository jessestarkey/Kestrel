"""Prove check_team.py rejects response team registers that break its rules. RS-1.2.1 to
RS-1.2.4.

Each case copies the team register and the IRP into a temporary folder outside the
repository, edits one, and runs the check on the copies.
Run from the repository root: python infra/response/test_check_team.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_team.py')
IRP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')
CASES = {
    'a role the IRP does not list': ('team.yaml', '  - role: Shutdown authority\n', '  - role: Shutdown officer\n'),
    'a role whose authority differs from the IRP': ('team.yaml', '    authority: Accountable for any model implicated in an incident, including withdrawing a model version\n', '    authority: Accountable for any model\n'),
    'an ISSO with no current appointment': ('team.yaml', 'appointment: APPT-2027-002', 'appointment: APPT-2027-009'),
    'an appointed ISSO left off the register': ('team.yaml', '  - { name: Kendra Voss, role: ISSO, appointment: APPT-2027-003, on_call: backup, admitted: [il5-cloud, data-center, operating-site-1, operating-site-2] }\n', ''),
    'an analyst without the analyst bundle': ('team.yaml', '  - { name: Wen Li, role: Security analyst, bundle: security-analyst,', '  - { name: Wen Li, role: Security analyst, bundle: developer,'),
    'a facility too few responders can enter': ('team.yaml', 'which Fleet Operations sponsors", min_admitted: 2 }\n  operating-site-2', 'which Fleet Operations sponsors", min_admitted: 4 }\n  operating-site-2'),
    'a primary rotation too small': ('team.yaml', 'name: Samir Haddad, role: Security analyst, bundle: security-analyst, on_call: primary', 'name: Samir Haddad, role: Security analyst, bundle: security-analyst, on_call: backup'),
    'staffing that differs from the register': ('team.yaml', '    isso: 3\n', '    isso: 2\n'),
    'staffing the IRP states differently': ('irp', 'three ISSOs and four security analysts', 'two ISSOs and four security analysts'),
    'a board threshold the IRP does not state': ('team.yaml', '  board_at_severities: [1, 2]\n', '  board_at_severities: [1]\n'),
    'an AI trigger with no reporting obligation': ('team.yaml', 'obligation: Vendor }', 'obligation: Press }'),
    'training that does not repeat each year': ('team.yaml', '  cycle_months: 12\n  before: on-call\n', '  cycle_months: 24\n  before: on-call\n'),
    'exercise pages that reach a live rotation': ('team.yaml', '    pages: trainee only\n', '    pages: the primary rotation\n'),
    'a module older than its runbook': ('team.yaml', '      runbooks: [CR-01, CR-02, CR-05]\n      aligned_irp_version: "1.11"\n', '      runbooks: [CR-01, CR-02, CR-05]\n      aligned_irp_version: "1.3"\n'),
    'a module naming a missing runbook': ('team.yaml', 'runbooks: [AR-08, AR-10]', 'runbooks: [AR-08, AR-99]'),
    'a role no module trains': ('team.yaml', 'Security analyst]\n', ']\n'),
    'a tooling line with an unknown contract': ('team.yaml', 'contract: C33,', 'contract: C99,'),
    'an endorsement granted once': ('team.yaml', '    kind: standing\n', '    kind: one-time\n'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    paths = {'team.yaml': os.path.join(tmp, 'team.yaml'), 'irp': os.path.join(tmp, 'irp.md')}

    def reset():
        shutil.copyfile(os.path.join(HERE, 'team.yaml'), paths['team.yaml'])
        shutil.copyfile(IRP, paths['irp'])

    def run():
        return subprocess.run([sys.executable, CHECK, paths['team.yaml'], paths['irp']], capture_output=True, text=True)

    reset()
    r = run()
    if r.returncode:
        sys.exit('the unbroken files fail the check: ' + r.stdout)
    for name, (which, old, new) in CASES.items():
        reset()
        text = open(paths[which], encoding='utf-8', newline='').read().replace('\r\n', '\n')
        # A role is removed from every module at once, so that case may match several lines.
        assert text.count(old) == 1 or name == 'a role no module trains' and text.count(old) > 1, f'{name}: the case no longer matches {which}'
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
