"""Prove check_business_impact.py rejects a broken business impact analysis.

Each case edits a copy of business-impact.yaml, or of the Contingency Plan, and expects
the check to fail for its own reason.
Run from the repository root: python infra/inventory/test_check_business_impact.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')
ORIG = {'register': open(os.path.join(HERE, 'business-impact.yaml'), encoding='utf-8').read(),
        'cp': open(CP, encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a score off the scale': ('register', 'flight-safety: [5, 5, 5, 5]', 'flight-safety: [6, 5, 5, 5]', 'score from 1 to 5'),
    'a horizon left unscored': ('register', 'mission-effect: [2, 4, 4, 4]', 'mission-effect: [2, 4, 4]', 'score from 1 to 5'),
    'an objective the scores do not give': ('register', '    recovery_objective: 7d\n', '    recovery_objective: 24h\n', 'which gives'),
    'a score that brings an objective forward': ('register', 'partner-trust: [1, 2, 4, 4]', 'partner-trust: [1, 4, 4, 4]', 'which gives'),
    'a rating lower than the output gives': ('register', '    output_effect: flight\n    why_output: A tampered release or model would run on the fleet.\n    mission_criticality: mission-critical',
                                             '    output_effect: flight\n    why_output: A tampered release or model would run on the fleet.\n    mission_criticality: mission-essential', 'which gives'),
    'an output the register does not rate': ('register', '    output_effect: program-work\n', '    output_effect: research\n', 'not one the register rates'),
    'an output with no reason': ('register', '    why_output: A poisoned model is caught at certification before it reaches the fleet.\n', '', 'no reason for its output'),
    'a process the other documents do not list': ('register', '- name: Retraining models', '- name: Retraining and evaluating models', 'in the register but not'),
    '4h figures that disagree with the plans': ('register', '4h: {rto: 240, rpo: 15}', '4h: {rto: 240, rpo: 30}', 'the register [240, 30]'),
    'an objective with no figures': ('register', '  7d: {rto: 10080, rpo: 1440}\n', '', 'no figures'),
    'a CCSD row that does not exist': ('register', 'ccsd_rows: [4]', 'ccsd_rows: [4, 19]', 'does not exist'),
    'a critical process resting on an administrative segment': ('register', 'segments: [Platform Prod]', 'segments: [Platform Prod, Platform Dev/Test]', 'processes that need it give'),
    'a critical segment no process needs': ('register', 'shared_segments: [Cloud hub, Recovery keys, VDI]', 'shared_segments: [Cloud hub, Recovery keys]', 'processes that need it give'),
    'a segment with no rating': ('register', 'segments: [ML Prod]', 'segments: [ML Prod, ML Stage]', 'no mission criticality'),
    'a process intolerable sooner than its recovery time, with no fallback': ('register', '    fallback: Flying the aircraft\n', '', 'names no manual fallback'),
    'a fallback the plan does not list': ('register', '    fallback: Flying the aircraft\n', '    fallback: Flying by hand\n', 'does not list'),
    'an objective with no basis': ('register', '    rpo: A day of experiment and training scratch can be rerun from the last snapshot, but a week of it costs a training cycle.\n', '', 'has no basis'),
    'objectives no program manager approved': ('register', 'by: Dana Whitfield, program manager', 'by: Dana Whitfield, Platform Team lead', 'program manager must approve'),
    'provisional objectives nothing confirms': ('register', 'status: confirmed\n  confirmed_by: RK-3.2.2', 'status: provisional\n  confirmed_by: RK-3.2.9', 'must name the full analysis'),
    # RK-3.2.2 and RK-3.2.3.
    'a process never worked through with its owner': ('register', "    execution:\n      mission_owner: Fleet Operations' operations lead", "    execution_draft:\n      mission_owner: Fleet Operations' operations lead", 'no execution record'),
    'a dependency the backups do not know': ('register', '        - Ground segment configuration\n', '        - Ground station configuration\n', 'not a system in the backup coverage baseline'),
    'a foundation left untraced': ('register', '      traced_to:\n        - Security monitoring platform\n      result', '      traced_to: []\n      result', 'does not trace its dependency'),
    'a dependency slower than its process': ('register', '        - Vulnerability monitor\n      traced_to:', '        - Vulnerability monitor\n        - Mission data lake\n      traced_to:', 'slower than its 4h'),
    'objectives confirmed with a process pending': ('register', '        - IT/OT staging servers\n      result: confirmed', '        - IT/OT staging servers\n      result: pending', 'processes are confirmed'),
    'a review older than the cadence': ('register', '        - IT/OT staging servers\n      result: confirmed\n      last_reviewed: DATE-PENDING', '        - IT/OT staging servers\n      result: confirmed\n      last_reviewed: 2027-01-02', 'not within 365 days'),
    'a trigger with no rerun': ('register', '  events: []', '  events:\n    - { date: 2028-07-01, change: A new partner nation, processes: [Releasing to partners] }', 'has no rerun'),
    'a moved objective with follow-ups undone': ('register', '  events: []', '  events:\n    - { date: 2028-07-01, change: A new payload, processes: [Collecting and ingesting data], reruns: {Collecting and ingesting data: 2028-07-02}, moved: true, follow_ups_done: [The Contingency Plan\'s Section 1] }', 'every follow-up'),
    'a plan objective that disagrees': ('cp', 'The training cluster and the snapshots | `7d` |', 'The training cluster and the snapshots | `24h` |', 'the Contingency Plan gives it'),
    'backups less often than the recovery point': ('cp', 'experimentation | Daily incremental, with a weekly full backup |', 'experimentation | Weekly |', 'cannot meet its'),
    'backups with no frequency': ('cp', '| `24h` | The data lake, the mission teams\' applications and databases, and Splunk | Daily |',
                                  '| `24h` | The data lake, the mission teams\' applications and databases, and Splunk | As needed |', 'names no frequency'),
}
check = os.path.join(HERE, 'check_business_impact.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        reg, cp = os.path.join(tmp, 'business-impact.yaml'), os.path.join(tmp, 'Contingency-Plan.md')
        for path, key in ((reg, 'register'), (cp, 'cp')):
            text = ORIG[key].replace(old, new) if key == which else ORIG[key]
            open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, check, reg], capture_output=True, text=True, env=dict(os.environ, BIA_CP=cp))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
