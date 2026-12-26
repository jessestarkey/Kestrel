"""Prove check_ml_source.py refuses a broken ML source register. AI-3.4.1 and AI-3.4.2.

Each case copies the register to a temporary directory, breaks one thing, and expects
the check to fail on the rule that covers it. The real register passes.
Run from the repository root: python infra/gitlab/test_check_ml_source.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CASES = {
    'a bundle the access model does not grant': [('      - { bundle: developer, team: ML Team, role: Developer }\n', '')],
    'an extra bundle in the population': [('      - { bundle: data-scientist, role: Developer }\n', '      - { bundle: data-scientist, role: Developer }\n      - { bundle: data-engineer, role: Developer }\n')],
    'an internal group': [('    visibility: private\n', '    visibility: internal\n')],
    'sharing with other groups allowed': [('    share_with_group_lock: true\n', '    share_with_group_lock: false\n')],
    'no membership lock': [('    membership_lock: true\n', '')],
    'forks allowed outside the top-level group': [('  prevent_forking_outside_group: true\n', '  prevent_forking_outside_group: false\n')],
    'a repository outside the group': [('kestrel/ml-team/notebooks', 'kestrel/platform-team/notebooks')],
    'a model not in the inventory': [('models: [person-detection]', 'models: [face-recognition]')],
    'a copy under a key that does not exist': [('{ key: vdi/desktop-disks }', '{ key: vdi/notebook-disks }')],
    'a copy with no encryption named': [('    encrypted_by: { key: ml-devtest/aks-disks }\n', '    encrypted_by: {}\n')],
    'a workspace resting on the performer': [('    encrypted_by: { key: ml-devtest/aks-disks }\n', '    encrypted_by: { performer: The performer }\n')],
    'a review that is not semi-annual': [('  cadence: Periodic (Semi-Annual)\n', '  cadence: Periodic (Annual)\n')],
    'a review overdue': [('  reviews:\n    - date: 2029-03-23\n', '  reviews:\n    - date: 2000-01-01\n'), ('    - date: 2029-09-21\n', '    - date: 2000-01-02\n'), ('    - date: 2030-03-19\n', '    - date: 2000-01-03\n')],
    'a detection that does not exist': [('    - ML source repository opened beyond its group\n', '    - ML source repository renamed\n')],
}
RULES = {
    'a bundle the access model does not grant': '(1)', 'an extra bundle in the population': '(1)',
    'an internal group': '(2)', 'sharing with other groups allowed': '(2)', 'no membership lock': '(2)',
    'forks allowed outside the top-level group': '(2)', 'a repository outside the group': '(3)',
    'a model not in the inventory': '(3)', 'a copy under a key that does not exist': '(4)',
    'a copy with no encryption named': '(4)', 'a workspace resting on the performer': '(4)', 'a review that is not semi-annual': '(5)', 'a review overdue': '(5)',
    'a detection that does not exist': '(6)',
}


def run(edits):
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, 'ml-source.yaml')
        t = open(os.path.join(HERE, 'ml-source.yaml'), encoding='utf-8').read()
        for old, new in edits:
            assert t.count(old) == 1, f'the case no longer matches the register: {old!r}'
            t = t.replace(old, new)
        open(p, 'w', encoding='utf-8').write(t)
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_ml_source.py'), p], capture_output=True, text=True, cwd=ROOT)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run([])
if r.returncode:
    failures.append(f'the real register fails: {r.stdout}{r.stderr}')
for name, edits in CASES.items():
    r = run(edits)
    if r.returncode == 0 or RULES[name] not in r.stdout:
        failures.append(f'{name}: expected a {RULES[name]} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_ml_source.py passes the real register and refuses all {len(CASES)} broken copies')
