"""Prove check_criticality.py rejects classifications that break one of its rules.

Each case edits a copy of the register or the IRP page and runs the check on the copies.
Run from the repository root: python infra/inventory/test_check_criticality.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def read(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read().replace('\r\n', '\n')


FILES = {
    'criticality.yaml': read(os.path.join(HERE, 'criticality.yaml')),
    'irp.md': read(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md')),
}
CASES = {
    'no annual review': ('criticality.yaml', '  cadence: annual\n', '  cadence: on request\n'),
    'a system left unrated': ('criticality.yaml', '  - { name: Model serving, rating: mission-essential, owner: ML }\n', ''),
    'a system rated twice': ('criticality.yaml', '  - { name: Model serving, rating: mission-essential, owner: ML }\n',
                             '  - { name: Model serving, rating: mission-essential, owner: ML }\n  - { name: Model serving, rating: mission-critical, owner: ML, why: x }\n'),
    'a system the baseline does not name': ('criticality.yaml', '  - { name: Model serving,', '  - { name: Model endpoints,'),
    'a rating outside the scheme': ('criticality.yaml', '{ name: Mission data lake, rating: mission-essential', '{ name: Mission data lake, rating: tier-2'),
    'an owner that is no team': ('criticality.yaml', '{ name: Model serving, rating: mission-essential, owner: ML }', '{ name: Model serving, rating: mission-essential, owner: The ML lead }'),
    'a direct dependency rated below its process': ('criticality.yaml', '  - { name: Ground segment configuration, rating: mission-critical,',
                                                    '  - { name: Ground segment configuration, rating: mission-essential,'),
    'an indirect dependency rated administrative': ('criticality.yaml', '  - { name: Security monitoring platform, rating: mission-support,',
                                                    '  - { name: Security monitoring platform, rating: administrative,'),
    'a rating above its floor with no reason': ('criticality.yaml', '    why: A wrong or tampered rule opens every flow the hubs guard, including the paths to the ground segment\n', ''),
    'a data store left unrated': ('criticality.yaml', '  hsms: { system: PKI and HSMs }\n', ''),
    'a data store mapped to an unrated system': ('criticality.yaml', '  hsms: { system: PKI and HSMs }\n', '  hsms: { system: Hardware security modules }\n'),
    'a data store with its own rating and no reason': ('criticality.yaml', '    why: It is held only until the Data Team curates it into a zone, where the zone\'s rating applies\n', ''),
    'too many mission-critical systems': ('criticality.yaml', 'top_level_limit: 10\n', 'top_level_limit: 6\n'),
    'an IRP table missing a level': ('irp.md', '| Mission-support | The security monitoring platform', '| Support | The security monitoring platform'),
    'an IRP that does not point to the register': ('irp.md', 'blob/main/infra/inventory/criticality.yaml) (`infra/inventory/criticality.yaml`)', 'blob/main/infra/inventory/) (the register)'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    files = dict(FILES)
    assert files[rel].count(old) >= 1, f'{name}: the case no longer matches {rel}'
    files[rel] = files[rel].replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        for f, text in files.items():
            with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_criticality.py'), os.path.join(tmp, 'criticality.yaml'),
                            os.path.join(ROOT, 'infra', 'backup', 'coverage.yaml'), os.path.join(ROOT, 'infra', 'catalog', 'stores.yaml'),
                            os.path.join(tmp, 'irp.md')], capture_output=True, text=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
with tempfile.TemporaryDirectory() as tmp:
    for f, text in FILES.items():
        with open(os.path.join(tmp, f), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(text)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_criticality.py'), os.path.join(tmp, 'criticality.yaml'), '', '',
                        os.path.join(tmp, 'irp.md')], capture_output=True, text=True)
    if r.returncode:
        failed.append('the sound copies: ' + r.stdout.strip() + r.stderr.strip()[-200:])
if failed:
    sys.exit(f'{len(failed)} cases went the wrong way: {failed}')
print(f'{len(CASES)} broken copies rejected, and the sound copies accepted')
