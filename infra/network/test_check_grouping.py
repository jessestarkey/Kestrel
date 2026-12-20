"""Prove check_grouping.py rejects rules that name addresses instead of groups.

Each case edits a copy of flows.yaml, or of one namespace manifest, in a temporary folder
outside the repository, and expects the check to fail for its own reason.
Run from the repository root: python infra/network/test_check_grouping.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_grouping.py')
NS = os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
FLOWS = open(os.path.join(HERE, 'flows.yaml'), encoding='utf-8').read()
PORTAL = os.path.join('mt1-prod', 'analyst-portal.yaml')
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a subnet with no tier': ('flows', '    agent-tools: { tier: application,', '    agent-tool: { tier: application,', 'subnet agent-tools has no tier'),
    'a tier that says nothing of what it holds': ('flows', '    dns: { tier: infrastructure, holds: The cloud DNS resolvers }', '    dns: { tier: infrastructure }', 'names its tier and what it holds'),
    'a flow naming an address': ('flows', '      - { from: [edge], to: apim, ports: [ssl], serves: Edge services }', '      - { from: [10.20.16.0/24], to: apim, ports: [ssl], serves: Edge services }', 'names the address 10.20.16.0/24'),
    'a mission spoke without its vendor': ('flows', '    team: Mission Team 1\n    payload_vendor: Payload Vendor A\n    environment: prod', '    team: Mission Team 1\n    environment: prod', 'payload-vendor tag'),
    'a namespace without its app label': ('ns', '    kestrel.mil/app: analyst-portal\n    kestrel.mil/payload-vendor', '    kestrel.mil/payload-vendor', 'no kestrel.mil/app label'),
    'a namespace without its vendor label': ('ns', '    kestrel.mil/payload-vendor: payload-vendor-a\n', '', 'exactly when its spoke'),
    'a policy naming an ad hoc address': ('ns', '        cidr: 10.10.20.0/24', '        cidr: 10.10.20.5/32', "10.10.20.5/32, which is no group's range"),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    flows = os.path.join(tmp, 'flows.yaml')
    ns = os.path.join(tmp, 'namespaces')
    shutil.copytree(NS, ns)
    portal = open(os.path.join(NS, PORTAL), encoding='utf-8').read()

    def run(which=None, old=None, new=None):
        open(flows, 'w', encoding='utf-8').write(FLOWS.replace(old, new) if which == 'flows' else FLOWS)
        open(os.path.join(ns, PORTAL), 'w', encoding='utf-8').write(portal.replace(old, new) if which == 'ns' else portal)
        r = subprocess.run([sys.executable, CHECK, flows, ns], capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    code, out = run()
    if code:
        failed.append('the grouping: ' + out)
    for name, (which, old, new, expect) in CASES.items():
        assert (FLOWS if which == 'flows' else portal).count(old) == 1, f'{name}: the case no longer matches its file'
        code, out = run(which, old, new)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The grouping passes, and {len(CASES)} broken copies are rejected')
