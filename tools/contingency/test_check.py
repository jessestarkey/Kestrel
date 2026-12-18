"""Prove check.py rejects a Contingency Plan register or page that breaks one of its rules.

Each case edits a copy of the register or the CP page and runs the check on the copies.
Run from the repository root: python tools/contingency/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'plan.yaml': read(os.path.join(HERE, 'plan.yaml')),
    'cp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')),
}
CASES = {
    'a role no one fills': ('plan.yaml', '  - role: Telecommunications liaison\n', '  - role: Carrier liaison\n'),
    'a backup who is the primary': ('plan.yaml', '    backup: Chief engineer\n', '    backup: Program manager\n'),
    'one way to reach people': ('plan.yaml', '  methods: [paging service, government phone]\n', '  methods: [paging service]\n'),
    'email as a way to reach people': ('plan.yaml', '  methods: [paging service, government phone]\n', '  methods: [paging service, government phone, email]\n'),
    'business hours only': ('plan.yaml', '  after_hours: true\n', '  after_hours: false\n'),
    'a Section 2 table that differs': ('cp.md', '| Restore team | The Platform Team\'s restore operators | IT Operations administrators |',
                                       '| Restore team | The Platform Team\'s restore operators | The Security Team |'),
    'a party consulted on nothing': ('plan.yaml', '    consulted_on: Activation, staging, work seats, and priority access\n', ''),
    'a Section 7 party missing from the register': ('cp.md', '| The circuit carriers | Their priority', '| The circuit carriers and DISA | Their priority'),
    'a consulted party with no copy': ('plan.yaml', '  - { holder: Microsoft, portion: "The provider service identifiers in Section 7" }\n', ''),
    'Fleet Operations with only part of the plan': ('plan.yaml', '  - { holder: Fleet Operations, portion: full }\n', '  - { holder: Fleet Operations, portion: "Section 5" }\n'),
    'no printed copy at the operating sites': ('plan.yaml', 'printed_copies: [data center, alternate site, each operating site]\n', 'printed_copies: [data center, alternate site]\n'),
    'disclosure rules set without the PSO': ('plan.yaml', '  set_with: [program counsel, PSO]\n', '  set_with: [program counsel]\n'),
    'a partner told directly': ('plan.yaml', '      through: The foreign disclosure officer, first\n', '      through: The mission team lead\n'),
    'a rule with no releaser': ('plan.yaml', '      released_by: Recovery coordinator\n', ''),
    'a sharing table that differs': ('cp.md', '| The CSSP | What it needs to monitor the recovery, under its service agreement | ISSM |',
                                     '| The CSSP | Anything it asks for | ISSM |'),
    'holders not told of a revision': ('plan.yaml', '  notify_holders: true\n', '  notify_holders: false\n'),
    'a trigger the CP does not list': ('cp.md', '- A change to someone on the roster\n', ''),
    'approval by someone other than the board': ('plan.yaml', '  approved_by: Configuration Control Board\n', '  approved_by: Program manager\n'),
    'an Approval section citing no decision': ('cp.md', 'chaired by the chief engineer, in [CCB-2027-134](Configuration-Control-Board-Decision-Log).', 'chaired by the chief engineer.'),
    'an owner the policy framework does not name': ('plan.yaml', 'owner: Platform Team\n', 'owner: IT Operations\n'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) == 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'plan.yaml'), os.path.join(tmp, 'cp.md')],
                           capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), os.path.join(tmp, 'plan.yaml'), os.path.join(tmp, 'cp.md')],
                       capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip())
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
