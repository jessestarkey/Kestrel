"""Prove check.py refuses a broken system prompt inventory. AI-8.10.1 and AI-8.10.2.

Each case copies the register and the prompt files to a temporary directory, breaks one
thing, and expects the check to fail on the rule that covers it. The real inventory passes.
Run from the repository root: python infra/prompts/test_check.py
"""
import glob, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# PRM-001's first version date, read from the register so no case depends on a date.
V1 = str(yaml.safe_load(open(os.path.join(HERE, 'register.yaml'), encoding='utf-8'))['prompts'][0]['versions'][0]['date'])
# Each case: edits to the register as (old, new), an optional prompt file edit, and the rule.
CASES = {
    'a use case on the foundation model with no prompt': ([('  - id: PRM-004\n    use_case: AIUC-007', '  - id: PRM-004\n    use_case: AIUC-006')], None, '(1)'),
    'a model the use case does not run': ([('    use_case: AIUC-006\n    application: alert-triage\n    model: foundation', '    use_case: AIUC-006\n    application: alert-triage\n    model: embedding')], None, '(1)'),
    'the wrong application record': ([('    application: alert-triage\n', '    application: coding-agent\n')], None, '(1)'),
    'no rollback time': ([('    rollback_hours: 4\n    versions:\n      - version: 1\n        digest: 3064', '    versions:\n      - version: 1\n        digest: 3064')], None, '(2)'),
    'an ISSO who holds no appointment': ([('    isso: Tomás Herrera\n', '    isso: Jordan Ellery\n')], None, '(2)'),
    'a prompt outside prompts/': ([('    repository_path: prompts/kestrel-instructions.md', '    repository_path: AGENTS.md')], None, '(2)'),
    'a prompt changed without approval': ([], ('alert-triage.md', 'You have no tools, and you take no action.', 'You may close findings that look benign.'), '(3)'),
    'a version approved by its requester': ([('        requested_by: Owen Pritchard\n        rationale: The first instructions', '        requested_by: Priya Raman\n        rationale: The first instructions')], None, '(4)'),
    'a version with no board decision': ([('        board: CCB-2027-148\n  - id: PRM-002', '        board: none\n  - id: PRM-002')], None, '(4)'),
    'an emergency with no retrospective': ([('        approved_by: Tomás Herrera\n', '        approved_by: Tomás Herrera\n        emergency: true\n        justification: An injection seen in production\n')], None, '(4)'),
    'an emergency reviewed too late': ([('        approved_by: Tomás Herrera\n', '        approved_by: Tomás Herrera\n        emergency: true\n        justification: An injection seen in production\n'
                                         '        retrospective: { by: Priya Raman, date: 2099-01-01 }\n')], None, '(4)'),
    'a team left out of discovery': ([('  asked: [Security, Mission Team 1, Mission Team 2, Platform]', '  asked: [Security, Mission Team 1, Platform]')], None, '(5)'),
}
PASSES = {
    'an emergency reviewed the same day': [('        approved_by: Tomás Herrera\n',
                                            '        approved_by: Tomás Herrera\n        emergency: true\n        justification: An injection seen in production\n'
                                            f'        retrospective: {{ by: Priya Raman, date: {V1} }}\n')],
}


def run(edits, file_edit=None, stray=False):
    d = tempfile.mkdtemp()
    env = dict(os.environ)
    try:
        if stray:
            os.makedirs(os.path.join(d, 'tree', 'services', 'triage', 'prompts'))
            open(os.path.join(d, 'tree', 'services', 'triage', 'prompts', 'system.md'), 'w', encoding='utf-8').write('An unregistered prompt.\n')
            env['PROMPTS_SWEEP'] = os.path.join(d, 'tree')
        for f in glob.glob(os.path.join(HERE, '*.md')) + [os.path.join(HERE, 'register.yaml')]:
            shutil.copy(f, d)
        p = os.path.join(d, 'register.yaml')
        t = open(p, encoding='utf-8').read()
        for old, new in edits:
            assert t.count(old) == 1, f'the case no longer matches the register: {old!r}'
            t = t.replace(old, new)
        open(p, 'w', encoding='utf-8').write(t)
        if file_edit:
            fp = os.path.join(d, file_edit[0])
            ft = open(fp, encoding='utf-8').read()
            assert ft.count(file_edit[1]) == 1
            open(fp, 'w', encoding='utf-8').write(ft.replace(file_edit[1], file_edit[2]))
        return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), p], capture_output=True, text=True, cwd=ROOT, env=env)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run([])
if r.returncode:
    failures.append(f'the real inventory fails: {r.stdout}')
for name, edits in PASSES.items():
    r = run(edits)
    if r.returncode:
        failures.append(f'{name}: expected a pass, got {r.stdout}')
for name, (edits, file_edit, rule) in CASES.items():
    r = run(edits, file_edit)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
r = run([], stray=True)
if r.returncode == 0 or '(5)' not in r.stdout:
    failures.append(f'a prompt outside the inventory: expected a (5) failure, got {r.stdout}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'infra/prompts/check.py passes the real inventory and {len(PASSES)} good copy, and refuses all {len(CASES)} broken copies and a stray prompt')
