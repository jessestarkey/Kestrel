"""Prove check_service_authentication.py rejects broken service authentication rules.

Each case edits a copy of workloads.yaml, or of one Kubernetes manifest, in a temporary
folder outside the repository, and expects the check to fail for its own reason.
Run from the repository root: python infra/identity/test_check_service_authentication.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_service_authentication.py')
K8S = os.path.join(ROOT, 'infra', 'kubernetes')
REG = open(os.path.join(HERE, 'workloads.yaml'), encoding='utf-8').read()
PARTNER = os.path.join('namespaces', 'mt2-prod', 'partner-api.yaml')
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a class presenting no known certificate': ('reg', '      server: mesh-workload\n', '      server: mesh-tls\n', "presents 'mesh-tls'"),
    'a class with plain bearer client authentication': ('reg', '      client_auth: mtls\n      trust: internal\n      enforced_by:\n        - { file: infra/kubernetes/baseline', '      client_auth: bearer\n      trust: internal\n      enforced_by:\n        - { file: infra/kubernetes/baseline', 'must be mtls, workload-identity, or user'),
    'mutual TLS trusting the partner anchors': ('reg', '      client_auth: mtls\n      trust: internal\n      enforced_by:\n        - { file: infra/splunk', '      client_auth: mtls\n      trust: partner_api\n      enforced_by:\n        - { file: infra/splunk', 'trusts only the internal anchors'),
    'internal trust widened to the ECA': ('reg', '      anchors: [kestrel-root-ca]\n', '      anchors: [kestrel-root-ca, eca]\n', 'the program root alone'),
    'an anchor that does not exist': ('reg', '      anchors: [kestrel-root-ca, partner-pkis, eca]', '      anchors: [kestrel-root-ca, partner-pkis, eca, nato-pki]', 'nato-pki is no authority'),
    'an enforcement file that no longer holds its text': ('reg', '{ file: infra/splunk/platform.yaml, text: "require_client_cert: true" }', '{ file: infra/splunk/platform.yaml, text: "require_client_cert: false" }', 'does not hold'),
    'an exception without its compensating control': ('reg', '      compensating: Each listener accepts only its senders\' management networks, and the hub firewalls carry only those flows\n', '', 'what stands in'),
    'a namespace relaxed to permissive': ('k8s', '  mtls:\n    mode: STRICT', '  mtls:\n    mode: PERMISSIVE', 'relaxes mesh mutual TLS'),
}

tmp = tempfile.mkdtemp()
failed = []
try:
    reg = os.path.join(tmp, 'workloads.yaml')
    k8s = os.path.join(tmp, 'kubernetes')
    shutil.copytree(K8S, k8s)
    orig_partner = open(os.path.join(K8S, PARTNER), encoding='utf-8').read()

    def run(which=None, old=None, new=None):
        open(reg, 'w', encoding='utf-8').write(REG.replace(old, new) if which == 'reg' else REG)
        open(os.path.join(k8s, PARTNER), 'w', encoding='utf-8').write(orig_partner.replace(old, new) if which == 'k8s' else orig_partner)
        r = subprocess.run([sys.executable, CHECK, reg], capture_output=True, text=True, env=dict(os.environ, SERVICE_AUTH_K8S=k8s))
        return r.returncode, r.stdout + r.stderr

    code, out = run()
    if code:
        failed.append('the rules: ' + out)
    for name, (which, old, new, expect) in CASES.items():
        assert (REG if which == 'reg' else orig_partner).count(old) == 1, f'{name}: the case no longer matches its file'
        code, out = run(which, old, new)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'The rules pass, and {len(CASES)} broken copies are rejected')
