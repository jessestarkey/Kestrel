"""Prove check_fleet_containment.py rejects ratings or a runbook that break a rule.

Each case edits a copy of one file, written outside the repository, and runs the check on
it. The real files are never changed.
Run from the repository root: python infra/response/test_check_fleet_containment.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {
    'ratings': os.path.join(HERE, 'fleet-containment.yaml'),
    'runbook': os.path.join(HERE, 'fleet-runbook.yaml'),
    'irp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'),
}
ORIG = {k: open(p, encoding='utf-8').read().replace('\r\n', '\n') for k, p in FILES.items()}
CASES = {
    'a station contained in flight': ('ratings', '    classes: [Ground control stations]\n    consequence: Isolating a station in flight takes away its aircraft\'s commands until another station takes control or the lost-link procedure lands it\n    airborne: prohibited',
                                      '    classes: [Ground control stations]\n    consequence: Isolating a station in flight takes away its aircraft\'s commands until another station takes control or the lost-link procedure lands it\n    airborne: operations-approval'),
    'an unattended rating': ('ratings', '    airborne: operations-approval\n    ground: fleet-operations\n    procedure: MC-8', '    airborne: operations-approval\n    ground: automatic\n    procedure: MC-8'),
    'an unknown asset free to contain': ('ratings', 'default: operations-approval', 'default: fleet-operations'),
    'a class nobody rates': ('ratings', '    classes: [Ground segment network]\n', '    classes: []\n'),
    'a class the device register lacks': ('ratings', '    classes: [Operating site services]\n', '    classes: [Operating site services, Payload ground station]\n'),
    'an asset with no procedure': ('ratings', '    procedure: MC-5\n', '    procedure: MC-9\n'),
    'a step with no safe state': ('runbook', ', safe_state: The launcher is disarmed and pinned }\n      - { by: Fleet Operations maintainer, do: Shut the launcher controller', ' }\n      - { by: Fleet Operations maintainer, do: Shut the launcher controller'),
    'a procedure with no degraded mode': ('runbook', '    degraded_mode: The fleet flies one aircraft short\n', ''),
    'a runbook not pre-approved': ('runbook', "approved_by: Fleet Operations' operations lead\n", ''),
    'rehearsal on a live station': ('runbook', 'rehearsal: [discussion, simulator]', 'rehearsal: [discussion, live station]'),
    'an approval deadline too long': ('ratings', '  answer_within_minutes: 10\n', '  answer_within_minutes: 60\n'),
    'no rule for an unanswered request': ('ratings', '  no_answer: The action stays held, and the incident lead escalates to the operations lead\'s chain\n', ''),
    'a conduit cut longer than the IRP allows': ('ratings', '    limit_hours: 4\n', '    limit_hours: 8\n'),
    'an annual review dropped': ('ratings', 'review_cadence: Periodic (Annual)', 'review_cadence: Periodic (Event-Driven)'),
    'the IRP rating differing from the register': ('irp', '| Datalink | Prohibited | Operations approval |', '| Datalink | Operations approval | Operations approval |'),
    'an IRP row the register lacks': ('irp', '| Operating site services | Operations approval | Fleet Operations may act |\n', '| Operating site services | Operations approval | Fleet Operations may act |\n| Payload workstation | Prohibited | Prohibited |\n'),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    for name, (which, old, new) in CASES.items():
        assert ORIG[which].count(old) == 1, f'{name}: the case does not match the {which} exactly once'
        paths = []
        for k in ('ratings', 'runbook', 'irp'):
            p = os.path.join(tmp, f'{k}.txt')
            with open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(ORIG[k].replace(old, new) if k == which else ORIG[k])
            paths.append(p)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet_containment.py')] + paths, capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_fleet_containment.py')], capture_output=True, text=True)
if r.returncode:
    failed.append('the real files')
    print(r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases went wrong: {failed}')
print(f'{len(CASES)} broken cases rejected, and the real files accepted')
