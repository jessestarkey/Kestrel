"""Prove check_behavior.py rejects a behavior analytics register that breaks its rules.

Each case edits a copy of behavior.yaml and runs the check on the copy, written outside
the repository so a killed run leaves nothing behind.
Run from the repository root: python infra/detection/test_check_behavior.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
with open(os.path.join(HERE, 'behavior.yaml'), encoding='utf-8', newline='') as f:
    TEXT = f.read().replace('\r\n', '\n')

CASES = {
    'an approval without program counsel': ('    - { party: program counsel, record: evidence/DE/DE-1/DE-1.6/DE-1.6.1/delivery-pso-monitoring-scope.md }\n', ''),
    'an approval whose record is missing': ('    - { party: the privacy officer, record: evidence/DE/DE-1/DE-1.6/DE-1.6.1/delivery-pso-monitoring-scope.md }\n',
                                            '    - { party: the privacy officer, record: evidence/DE/DE-1/DE-1.6/DE-1.6.1/delivery-privacy.md }\n'),
    'profiling before approval': ('  profiling: approved\n', '  profiling: requested\n'),
    'a person category the directory never writes': ('categories: [person, tier0, tier1]', 'categories: [person, tier0, tier1, partner]'),
    'a category left out with no watcher': ('  left_out: { categories: [break_glass], watched_by: Emergency Access }\n', '  left_out: { categories: [break_glass] }\n'),
    'a window shorter than a quarter': ('  window_days: 120\n', '  window_days: 60\n'),
    'a minimum history the report does not use': ('  min_history_days: 30\n', '  min_history_days: 14\n'),
    'a weight the report does not apply': ('{ id: source, weight: 15,', '{ id: source, weight: 25,'),
    'a signal the report does not score': ('    - { id: timing, weight: 10, what: Activity before its usual first hour or after its usual last hour }\n', ''),
    'a decay the report does not apply': ('  decay: 0.7\n', '  decay: 0.5\n'),
    'tiers out of order': ('{ id: investigate, at: 70,', '{ id: investigate, at: 30,'),
    'a correlation from a tier the report does not start at': ('  from_tier: review\n', '  from_tier: investigate\n'),
    'a case at a class count the report does not use': ('  min_classes: 2\n', '  min_classes: 3\n'),
    'a class from a detection that does not exist': ('{ id: compromise, from: Account shows two or more compromise indications }',
                                                      '{ id: compromise, from: Account compromised }'),
    'a hub without the privacy officer': ('who: "the PSO, program counsel, the privacy officer, and the ISSM"', 'who: "the PSO, program counsel, and the ISSM"'),
    'workflow steps out of order': ('    - { step: triage,', '    - { step: hub-first,'),
    'an incident outside the IRP': ('does: Declares the incident under IRP Section 2 and runs it under the IRP }', 'does: Opens a ticket }'),
    "a reviewers' role other than the insider risk view's": ('  role: kestrel_insider_risk\n', '  role: kestrel_analyst\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    p = os.path.join(tmp, 'behavior.yaml')
    for name, (old, new) in CASES.items():
        assert TEXT.count(old) == 1, f'{name}: the case no longer matches behavior.yaml'
        with open(p, 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(TEXT.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_behavior.py'), p], capture_output=True, text=True, cwd=ROOT)
        print(f"{'ok' if r.returncode else 'WRONG'}: the check rejects {name}")
        if not r.returncode:
            failed.append(name)
r = subprocess.run([sys.executable, os.path.join(HERE, 'check_behavior.py')], capture_output=True, text=True, cwd=ROOT)
if r.returncode:
    failed.append('the sound register: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken registers rejected, and the sound one accepted')
