"""Prove check_transition.py rejects a broken CNSA 2.0 transition plan. DA-3.2.2.

Each case edits a copy of the plan or KMP and runs the check against the copies.
Run from the repository root: python infra/crypto/test_check_transition.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'transition.yaml': os.path.join(HERE, 'transition.yaml'),
       'kmp.md': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Key-Management-Plan.md')}
CASES = {
    'an inventory entry with no step': ('transition.yaml', '  - { entry: dnssec,', '  - { entry: dnssec-old,'),
    'a target after its category deadline': ('transition.yaml', '{ entry: ipsec-circuits, category: networking, wave: 4, target: 2030-06-30,', '{ entry: ipsec-circuits, category: networking, wave: 4, target: 2032-06-30,'),
    'a signing key outside the signing category': ('transition.yaml', '{ entry: devtest-signing, category: signing,', '{ entry: devtest-signing, category: web-cloud,'),
    'a gate no register knows': ('transition.yaml', 'gate: { supplier: infoblox }', 'gate: { supplier: bluecat }'),
    'a symmetric step under another entry mitigation': ('transition.yaml', '{ entry: windows-rdp, mitigation: M12,', '{ entry: windows-rdp, mitigation: M1,'),
    'a wave starting before the one ahead of it': ('transition.yaml', 'under them", starts: 2029-04-01 }', 'under them", starts: 2028-12-01 }'),
    'a target before its wave starts': ('transition.yaml', '{ entry: fleet-signing, category: signing, wave: 1, target: 2029-06-30,', '{ entry: fleet-signing, category: signing, wave: 1, target: 2028-12-31,'),
    'long-lived data moved after short-lived data': ('transition.yaml', '{ entry: pki-root, category: niche, wave: 2, target: 2030-06-30,', '{ entry: pki-root, category: niche, wave: 2, target: 2031-06-30,'),
    'a milestone that passed undone': ('transition.yaml', '{ id: PQC-1, by: 2029-03-31,', '{ id: PQC-1, by: 2000-03-31,'),
    'a KMP missing a milestone': ('kmp.md', 'PQC-3', 'PQC-three'),
}

failed = []
for name, (rel, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for k, src in SRC.items():
            shutil.copy(src, os.path.join(tmp, k))
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_transition.py'), os.path.join(tmp, 'transition.yaml'),
                            os.path.join(tmp, 'kmp.md')], capture_output=True, text=True, cwd=ROOT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode == 0:
        failed.append(name)
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken plans passed the check: {failed}')
print(f'{len(CASES)} broken transition plans rejected')
