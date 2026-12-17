"""Prove check.py rejects a VPMP that has drifted from its sources.

Each case writes an edited copy of the plan and expects the check to fail.
Run from the repository root: python tools/vpmp/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PLAN = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Vulnerability-and-Patch-Management-Plan.md'), encoding='utf-8').read()
CASES = {
    'a combination with no tier': ('| No | No | No | No | `next-upgrade` |\n', ''),
    'a tier the job does not apply': ('| Yes | No | Yes | Yes | `3-day` |', '| Yes | No | Yes | Yes | `14-day` |'),
    'a fielded dependency deadline the job does not set': ('| `60-day` | 60 days |\n| `next-upgrade` | 180 days, or', '| `60-day` | 90 days |\n| `next-upgrade` | 180 days, or'),
    'a fielded dependency closed at merge': ('The deadline is met when the rebuilt release is running in every', 'The deadline is met when the fix merges, in every'),
    'a deadline the job does not set': ('| `14-day` | 14 days | |', '| `14-day` | 21 days | |'),
    'triage with no hand-off to investigation': ("Incident Response Plan's investigation procedure (`RS-2.2`)", 'Incident Response Plan'),
    'OT validation marked the wrong phase': ('*Traces to DI-4.8.5. From Phase 3.*', '*Traces to DI-4.8.5. From Phase 2.*'),
    'the approval rule restated': ("**Who approves.** The risk charter's acceptance-authority table decides,",
                                   "**Who approves.** The PMO ISSE approves Very Low residual risk anywhere. The risk charter's acceptance-authority table decides,"),
    'a review interval the gate does not enforce': ('A High or Critical exception is reviewed again within 90 days.', 'A High or Critical exception is reviewed again within 120 days.'),
    'no limit on an exception': ('An exception lasts at most a year, the risk charter\'s limit, and never', 'An exception never'),
}
failed = []
for name, (old, new) in CASES.items():
    assert PLAN.count(old) == 1, f'{name}: the case no longer matches the plan'
    with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', dir=HERE, suffix='.tmp') as f:
        f.write(PLAN.replace(old, new))
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), f.name], capture_output=True, text=True)
    os.unlink(f.name)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken plans passed the check')
print(f'{len(CASES)} broken plans rejected')
