"""Test check_gate.py: the real register passes, and each broken copy fails for its own reason."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_gate.py')
APP = os.path.join('threat-models', 'models', 'modular-apps-repo', 'confluence')
COPY = ['threat-models/register.yaml', 'threat-models/gate', os.path.dirname(APP), 'infra/jira', 'tools/clock.json',
        'tools/ai/board.yaml', 'tools/ai/tiers.py', '.github/workflows/threat-models.yml']


def build(root):
    for rel in COPY:
        src, dst = os.path.join(ROOT, rel), os.path.join(root, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)


def run(root):
    p = subprocess.run([sys.executable, CHECK, '--root', root], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


REG = 'threat-models/register.yaml'
# The first gate's review date, read from the register so the case follows each re-review.
import re
GATE_DATE = re.search(r'^      date: (\S+)\n      snapshot:', open(os.path.join(ROOT, REG), encoding='utf-8').read(), re.M).group(1)
TRACK = os.path.join(APP, '08-risk-tracking.yml')
CASES = {
    'an engine on a branch': (REG, 'commit: c0e9c90052eafb4710d77d9ffb798a8882fd329b', 'commit: master', 'pinned to a full commit'),
    'a workflow building another commit': ('.github/workflows/threat-models.yml', 'THREAGILE_COMMIT: c0e9c90052eafb4710d77d9ffb798a8882fd329b',
                                           'THREAGILE_COMMIT: 0000000000000000000000000000000000000000', 'does not build the pinned commit'),
    'an intake record with no entry': (REG, '  - id: TM-004\n    application: Dependency-Track\n    intake: dependency-track.yaml\n    rigor: data-flow\n    status: pending\n    # Due 2028-03-31, re-dated under POAM-2028-004 to 2028-06-30, and again at its\n    # 2028-06-30 rebaseline, to 2028-11-30 at its 2028-08-31 one, and to 2028-12-31 at its\n    # 2028-10-31 one, since no model was started. Re-dated to 2029-04-13 at its 2028-12-14\n    # rebaseline, after the seven platform models, and to 2029-06-12 at its 2029-03-14\n    # rebaseline, behind them still. Re-dated to 2029-06-26 at its 2029-05-14 rebaseline,\n    # and to 2029-06-29 at its 2029-06-11 rebaseline.\n    # Re-dated to 2030-05-31 at its 2029-06-25 rebaseline, its eighth, behind the seven\n    # platform models still. Re-dated to 2030-07-31 on 2030-05-31 with the milestones\n    # of POAM-2028-004, a move the ISSM sent to the government AO under condition C8.\n    # The government AO\'s ATO decision of 2030-08-30 granted 2030-10-31 for this gate under\n    # condition A1, in Section 3.7, and no further date will be granted. A slip goes to the\n    # AO in writing before the date (evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-2030.md).\n    due: 2030-10-31\n\n', '', 'dependency-track.yaml: needs exactly one register entry'),
    'a rigor lighter than the answers require': (REG, '    intake: gitlab.yaml\n    rigor: full', '    intake: gitlab.yaml\n    rigor: data-flow', 'its intake answers require full'),
    'an entry under the wrong name': (REG, 'application: Artifactory', 'application: JFrog', 'its intake record is Artifactory'),
    'an overdue pending model': (REG, '    intake: artifactory.yaml\n    rigor: data-flow\n    status: pending\n    # Due 2028-03-31, re-dated under POAM-2028-004 to 2028-06-30, and again at its\n    # 2028-06-30 rebaseline, to 2028-11-30 at its 2028-08-31 one, and to 2028-12-31 at its\n    # 2028-10-31 one, since no model was started. Re-dated to 2029-04-13 at its 2028-12-14\n    # rebaseline, after the seven platform models, and to 2029-06-12 at its 2029-03-14\n    # rebaseline, behind them still. Re-dated to 2029-06-26 at its 2029-05-14 rebaseline,\n    # and to 2029-06-29 at its 2029-06-11 rebaseline.\n    # Re-dated to 2030-05-31 at its 2029-06-25 rebaseline, its eighth, behind the seven\n    # platform models still. Re-dated to 2030-07-31 on 2030-05-31 with the milestones\n    # of POAM-2028-004, a move the ISSM sent to the government AO under condition C8.\n    # The government AO\'s ATO decision of 2030-08-30 granted 2030-10-31 for this gate under\n    # condition A1, in Section 3.7, and no further date will be granted. A slip goes to the\n    # AO in writing before the date (evidence/GV/GV-5/GV-5.7/GV-5.7.2/decision-ato-2030.md).\n    due: 2030-10-31', '    intake: artifactory.yaml\n    rigor: data-flow\n    status: pending\n    # Due 2028-03-31, re-dated under POAM-2028-004 to 2028-06-30, and again at its\n    # 2028-06-30 rebaseline, since no model was started.\n    due: 2027-12-01', 'was due 2027-12-01'),
    'a gate reviewed by someone else': (REG, f'confluence\n    gate:\n      reviewer: Jordan Ellery\n      date: {GATE_DATE}', f'confluence\n    gate:\n      reviewer: Platform Team lead\n      date: {GATE_DATE}', 'reviewed by the PMO ISSE'),
    'a gate reviewed before the intake approval': (REG, f'      date: {GATE_DATE}\n      snapshot: gate/TM-001', '      date: 2027-12-01\n      snapshot: gate/TM-001', 'between the intake approval and the clock'),
    'a snapshot from another engine': ('threat-models/gate/TM-001-confluence.json', '"engine_commit": "c0e9c90052eafb4710d77d9ffb798a8882fd329b"', '"engine_commit": "abc"', 'not this model run on the pinned engine'),
    'a gate cleared with findings open': (REG, 'TM-001-confluence.json\n      decision: returned', 'TM-001-confluence.json\n      decision: cleared', 'the gate is cleared, but 7'),
    'a gate returned with nothing open': (REG, 'TM-006-cloud-detection.json\n      decision: cleared', 'TM-006-cloud-detection.json\n      decision: returned', 'the gate is returned, but no Critical or High finding is open'),
    'a Critical left unchecked': (TRACK, '  dynamic-code-rce@confluence-plat-prod:\n    status: mitigated', '  dynamic-code-rce@confluence-plat-prod:\n    status: unchecked', 'the open findings are not the ones the gate review lists'),
    'a mitigation citing a row the model lacks': (TRACK, 'Mitigated in the design by the Session Management row.', 'Mitigated in the design by the Session Policy row.', 'cites a design row the model does not have'),
    'an acceptance with no expiration': (TRACK, '  missing-token-binding@entra-id:\n    status: in-progress', '  missing-token-binding@entra-id:\n    status: accepted', 'accepted with no expiration'),
    'an Elevated finding with no owner': (TRACK, 'Owner: Platform Team. Due: 2028-03-31. Run and record a restore', 'Due: 2028-03-31. Run and record a restore', 'is Elevated with no owner'),
    'a gate review listing a finding not open': (REG, '      open:\n        - backup-admin-privilege-separation-gap@psql-kestrel-confluence', '      open:\n        - dynamic-code-rce@confluence-plat-prod\n        - backup-admin-privilege-separation-gap@psql-kestrel-confluence', 'the open findings are not the ones the gate review lists'),
    'a stale tracking entry': (TRACK, 'risk_tracking:\n', 'risk_tracking:\n\n  missing-vault@retired-asset:\n    status: mitigated\n    justification: "Mitigated: an old decision."\n    ticket: X\n    date: 2027-12-23\n    checked_by: Jordan Ellery\n', 'matches no finding of the run'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, 'ok')
    build(root)
    code, out = run(root)
    if code != 0:
        failed.append('the real register: ' + out)
    for name, (rel, old, new, expect) in CASES.items():
        root = os.path.join(tmp, name.replace(' ', '-'))
        build(root)
        p = os.path.join(root, rel)
        text = open(p, encoding='utf-8').read()
        if text.count(old) != 1:
            failed.append(f'{name}: the case no longer matches its file')
            continue
        open(p, 'w', encoding='utf-8', newline='\n').write(text.replace(old, new))
        code, out = run(root)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')

if failed:
    sys.exit('\n'.join(failed))
print(f'The real register passes, and {len(CASES)} broken copies are rejected')
