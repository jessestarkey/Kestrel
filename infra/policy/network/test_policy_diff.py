"""Prove policy_diff.py surfaces each kind of network policy change, from the approved namespaces.

Run from the repository root: python infra/policy/network/test_policy_diff.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
NS = os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
sys.path.insert(0, HERE)
import policy_diff as pd  # noqa: E402

FILE = os.path.join('mt1-prod', 'analyst-portal.yaml')
ORIG = open(os.path.join(NS, FILE), encoding='utf-8').read()
DNS = """          podSelector:
            matchLabels:
              k8s-app: kube-dns
"""
assert ORIG.count(DNS) == 1, 'the DNS rule no longer matches the generated namespace'
CASES = {
    'nothing changed': (ORIG, set(), 0),
    'a new peer for an existing flow is added': (ORIG.replace(DNS, DNS + """        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: report-index
"""), {'added'}, 3),
    'a rule open to every namespace is broadened': (ORIG.replace(DNS, DNS + """        - namespaceSelector: {}
"""), {'broadened'}, 3),
    'a wide address range is broadened': (ORIG.replace(DNS, DNS + """        - ipBlock:
            cidr: 10.0.0.0/8
"""), {'broadened'}, 3),
    'a loosened default-deny is broadened': (ORIG.replace('  policyTypes: [Ingress, Egress]\n---', '  policyTypes: [Ingress]\n  ingress:\n    - {}\n---', 1), {'broadened'}, 3),
    'a dropped peer is removed and does not warn': ('extra-peer', ORIG, {'removed'}, 0),
}
failed = []
EXTRA = ORIG.replace(DNS, DNS + """        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: report-index
""")
for name, case in CASES.items():
    base_text, (text, kinds, code) = (EXTRA, case[1:]) if case[0] == 'extra-peer' else (ORIG, case)
    tmp = tempfile.mkdtemp()
    try:
        base, head = os.path.join(tmp, 'base'), os.path.join(tmp, 'head')
        shutil.copytree(NS, base)
        shutil.copytree(NS, head)
        open(os.path.join(head, FILE), 'w', encoding='utf-8').write(text)
        open(os.path.join(base, FILE), 'w', encoding='utf-8').write(base_text)
        got = {c[0] for c in pd.diff(base, head)}
        rc = subprocess.run([sys.executable, os.path.join(HERE, 'policy_diff.py'), base, head], capture_output=True).returncode
    finally:
        shutil.rmtree(tmp)
    ok = got == kinds and rc == code
    print(f"{'ok' if ok else 'FAILED'}: {name} ({sorted(got)}, exit {rc})")
    if not ok:
        failed.append(name)
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} network policy diff cases passed')
