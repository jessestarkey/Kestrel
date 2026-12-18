"""Prove check.py rejects broken network policy verification. AP-2.17.1 and AP-2.17.2.

Each case edits a copy of one input and expects the check to fail.
Run from the repository root: python infra/policy/network/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
GATE = os.path.join(INFRA, 'pipeline', 'templates', 'policy-gate.gitlab-ci.yml')
NS = os.path.join(INFRA, 'kubernetes', 'namespaces')
CON = os.path.join(INFRA, 'kubernetes', 'admission', 'policies', 'constraints', 'default-deny.yaml')
SYNC = os.path.join(INFRA, 'kubernetes', 'admission', 'sync.yaml')
PORTAL = os.path.join('mt1-prod', 'analyst-portal.yaml')

# (input, old text, new text). The namespace cases edit the analyst portal's file.
CASES = {
    'a manifest gate without the network policy check': ('gate', '    - conftest test --combine --policy infra/policy/network', '    - echo skipped'),
    'a network policy diff that blocks the merge request': ('gate', '    exit_codes: [3]', '    exit_codes: [1]'),
    'a network policy diff that ignores flow map changes': ('gate', ', infra/network/flows.yaml]', ']'),
    'a network policy diff the reviewer cannot see': ('gate', '    expose_as: Network policy changes'+chr(10), ''),
    'a namespace without its team label': ('ns', '    kestrel.mil/team: mission-team-1\n', ''),
    'a namespace whose default-deny allows ingress': ('ns', '  name: default-deny\n  namespace: analyst-portal\nspec:\n  podSelector: {}\n  policyTypes: [Ingress, Egress]\n',
                                                      '  name: default-deny\n  namespace: analyst-portal\nspec:\n  podSelector: {}\n  policyTypes: [Ingress, Egress]\n  ingress: [{}]\n'),
    'a namespace whose default-deny covers only ingress': ('ns', '  podSelector: {}\n  policyTypes: [Ingress, Egress]\n', '  podSelector: {}\n  policyTypes: [Ingress]\n'),
    'a constraint left in dry run': ('con', 'enforcementAction: deny', 'enforcementAction: dryrun'),
    'a constraint that checks deployments only': ('con', 'kinds: [Pod]', 'kinds: [Deployment]'),
    'no sync of network policies': ('sync', '      - { group: networking.k8s.io, version: v1, kind: NetworkPolicy }\n', ''),
}


def run(gate=GATE, ns=NS, con=CON, sync=SYNC):
    return subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), gate, ns, con, sync],
                          capture_output=True, text=True).returncode


assert run() == 0, 'check.py fails on the committed files'
failed = []
for name, (which, old, new) in CASES.items():
    with tempfile.TemporaryDirectory() as tmp:
        if which == 'ns':
            target = os.path.join(tmp, 'namespaces')
            shutil.copytree(NS, target)
            path = os.path.join(target, PORTAL)
            kw = {'ns': target}
        else:
            src = {'gate': GATE, 'con': CON, 'sync': SYNC}[which]
            path = os.path.join(tmp, os.path.basename(src))
            shutil.copy(src, path)
            kw = {which: path}
        text = open(path, encoding='utf-8').read()
        assert text.count(old) == 1, f'{name}: the case no longer matches its input'
        open(path, 'w', encoding='utf-8').write(text.replace(old, new))
        rc = run(**kw)
    if rc == 0:
        failed.append(name)
    print(f"{'rejected' if rc else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken setups passed the check')
print(f'{len(CASES)} broken setups rejected')
