"""Prove check_business_impact.py rejects a broken business impact analysis.

Each case edits a copy of business-impact.yaml and expects the check to fail.
Run from the repository root: python infra/inventory/test_check_business_impact.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'business-impact.yaml'), encoding='utf-8').read()
CASES = {
    'a score off the scale': ('flight-safety: [5, 5, 5, 5]', 'flight-safety: [6, 5, 5, 5]'),
    'a horizon left unscored': ('mission-effect: [2, 4, 4, 4]', 'mission-effect: [2, 4, 4]'),
    'a tier the scores do not give': ('a week without retraining lets them drift from the mission.\n    tier: tier3',
                                      'a week without retraining lets them drift from the mission.\n    tier: tier2'),
    'a score that moves a process into Tier 1': ('partner-trust: [1, 2, 4, 4]', 'partner-trust: [1, 4, 4, 4]'),
    'a process the other documents do not list': ('- name: Retraining models', '- name: Retraining and evaluating models'),
    'Tier 1 objectives that disagree with the plans': ('tier1: {rto: 240, rpo: 15}', 'tier1: {rto: 240, rpo: 30}'),
    'a CCSD row that does not exist': ('ccsd_rows: [4]', 'ccsd_rows: [4, 19]'),
    'a Tier 1 process resting on a Tier 3 segment': ('segments: [Platform Prod]', 'segments: [Platform Prod, Platform Dev/Test]'),
    'a Tier 1 segment no process needs': ('shared_segments: [Cloud hub, Recovery keys, VDI]', 'shared_segments: [Cloud hub, Recovery keys]'),
    'a segment with no tier': ('segments: [ML Prod]', 'segments: [ML Prod, ML Stage]'),
}
check = os.path.join(HERE, 'check_business_impact.py')
failed = []
for name, (old, new) in CASES.items():
    assert ORIG.count(old) == 1, f'{name}: the case no longer matches business-impact.yaml'
    with tempfile.NamedTemporaryFile('w', suffix='.yaml', delete=False, encoding='utf-8', dir=HERE) as f:
        f.write(ORIG.replace(old, new))
    r = subprocess.run([sys.executable, check, f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check')
print(f'{len(CASES)} broken cases rejected')
