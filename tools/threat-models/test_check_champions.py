"""Prove check_champions.py refuses a broken champion register.

Each case copies what the check reads into a temporary root, edits the register, and
expects the check to fail. The real register must pass.
Run from the repository root: python tools/threat-models/test_check_champions.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = os.path.join('threat-models', 'champions.yaml')
COPY = ['threat-models', 'infra/jira', 'tools/ai', 'infra/identity/training.yaml', 'tools/appointments/register.yaml',
        'tools/github/wiki/Application-Security-Plan.md', 'tools/clock.json']
CASES = {
    'a team with no champion': ('  - team: Mission Team 2\n    champion: Hannah Lindqvist\n', '  - team: Fleet Operations\n    champion: Hannah Lindqvist\n'),
    'one engineer championing two teams': ('champion: Samuel Okafor', 'champion: Elena Brandt'),
    'an ISSO as a champion': ('champion: Rafael Quintero', 'champion: Priya Raman'),
    'designated with no workshop': ('    champion: Wei Lin Hart\n    status: in-training', '    champion: Wei Lin Hart\n    status: designated'),
    'designated without a cleared model': ('    status: in-training\n    workshop: DATE-PENDING\n    co_facilitated: none\n  - team: Data Team',
                                           '    status: designated\n    workshop: 2028-06-01\n    co_facilitated: TM-002\n  - team: Data Team'),
    'a trigger on a question intake never asks': ('{ item: Reach into the fleet, any_of', '{ item: Reach into orbit, any_of'),
    'a trigger on an option intake never offers': ('any_of: [Public or B2B API, Webhook receiver, WebRTC]', 'any_of: [Public or B2B API, Carrier pigeon]'),
    'no trigger for the most sensitive data': ('  - reason: the most sensitive data\n', '  - reason: sensitive data, sometimes\n'),
    'the workshop recorded nowhere': ('recorded_through: Training Completion', 'recorded_through: a spreadsheet'),
}


def run(edit):
    with tempfile.TemporaryDirectory() as d:
        for c in COPY:
            src, dst = os.path.join(ROOT, c), os.path.join(d, c)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, dst)
        if edit:
            p = os.path.join(d, REG)
            t = open(p, encoding='utf-8').read()
            assert t.count(edit[0]) == 1, f'the case no longer matches the register: {edit[0]!r}'
            open(p, 'w', encoding='utf-8').write(t.replace(edit[0], edit[1]))
        return subprocess.run([sys.executable, os.path.join(HERE, 'check_champions.py'), '--root', d], capture_output=True, text=True)


failed = []
r = run(None)
print(f"{'accepted' if r.returncode == 0 else 'REFUSED'}: the real register")
if r.returncode:
    print(r.stdout, r.stderr)
    failed.append('the real register')
for name, edit in CASES.items():
    r = run(edit)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
    failed += [] if r.returncode else [name]
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'The real register passes, and {len(CASES)} broken registers are rejected')
