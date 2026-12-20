"""Prove ai_assessment.py refuses a broken AI threat assessment. GV-4.2.

Each case copies the assessment, or the estate map, into a temporary directory, breaks
one thing, and expects the check to fail on the rule that covers it. The real files pass.
Run from the repository root: python tools/threat-models/test_ai_assessment.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ASSESSMENT = os.path.join(ROOT, 'threat-models', 'ai-assessment.yaml')
ESTATE = os.path.join(ROOT, 'threat-models', 'ai-estate.yaml')
# Each case: the file it breaks, the text it replaces, the replacement, and the rule.
CASES = {
    'an estate map edited by hand': ('estate', '    AIUC-006:\n      name: AI-assisted alert triage\n', '    AIUC-006:\n      name: Alert triage\n', '(1)'),
    'a baseline digest from before a change': ('assessment', '  digest: ', '  digest: 0', '(2)'),
    'a baseline reviewed after the clock': ('assessment', '  reviewed: ', '  reviewed: 2099-01-01\n  old_reviewed: ', '(2)'),
    'a class left unranked': ('assessment', '    - class: rogue-agents\n', '    - class: rogue-agents-removed\n', '(4)'),
    'a rating off the charter\'s bands': ('assessment', '      likelihood: 4\n      impact: 4\n      rating: High\n',
                                         '      likelihood: 4\n      impact: 4\n      rating: Moderate\n', '(4)'),
    'a ranking out of order': ('assessment', '    - class: rogue-agents\n      likelihood: 1\n', '    - class: rogue-agents\n      likelihood: 5\n', '(4)'),
    'a class with no rationale': ('assessment', '      rationale: >-\n        No model raised a finding.', '      note: >-\n        No model raised a finding.', '(4)'),
    'a weakness on an asset no other use case shares': ('assessment', 'assets: [foundation-model, mission-data-lake]', 'assets: [aircraft]', '(5)'),
    'a weakness never entered in the register': ('assessment', '    risk: RISK-2028-010', '    risk: RISK-2099-999', '(5)'),
    'a review by someone not appointed ISSO': ('assessment', '  isso: Priya Raman', '  isso: Jordan Ellery', '(6)'),
    'a board decision that does not exist': ('assessment', '  board: AIRB-2028-003', '  board: AIRB-2099-001', '(6)'),
    'an ISSO review before the ranking': ('assessment', '  isso_date: ', '  isso_date: 2000-01-01\n  old_isso_date: ', '(6)'),
}


def run(case):
    d = tempfile.mkdtemp()
    try:
        files = {'assessment': os.path.join(d, 'ai-assessment.yaml'), 'estate': os.path.join(d, 'ai-estate.yaml')}
        shutil.copy(ASSESSMENT, files['assessment'])
        shutil.copy(ESTATE, files['estate'])
        if case:
            which, old, new, _ = case
            t = open(files[which], encoding='utf-8').read()
            assert t.count(old) == 1, f'the case no longer matches {which}: {old!r}'
            open(files[which], 'w', encoding='utf-8').write(t.replace(old, new))
        env = dict(os.environ, AI_ASSESSMENT=files['assessment'], AI_ESTATE=files['estate'])
        return subprocess.run([sys.executable, os.path.join(HERE, 'ai_assessment.py'), '--check'], capture_output=True, text=True, env=env, cwd=ROOT)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
base = run(None)
if base.returncode:
    failures.append(f'the real assessment fails: {base.stdout}{base.stderr}')
for name, case in CASES.items():
    r = run(case)
    if r.returncode == 0 or case[3] not in r.stdout:
        failures.append(f'{name}: expected a {case[3]} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'ai_assessment.py passes the real assessment and refuses all {len(CASES)} broken copies')
