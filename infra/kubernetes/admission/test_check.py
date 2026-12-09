"""Prove check.py rejects broken image signing and admission settings.

Each case copies this directory, edits one file, and expects the check to fail.
Run from the repository root: python infra/kubernetes/admission/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['gatekeeper-values.yaml', 'ratify-values.yaml', 'constraint.yaml', 'ratify-verification-template.yaml', 'trust-prod.yaml', 'trust-devtest.yaml']
CASES = {
    'a webhook that fails open': ('gatekeeper-values.yaml', 'validatingWebhookFailurePolicy: Fail', 'validatingWebhookFailurePolicy: Ignore'),
    'Gatekeeper without external data': ('gatekeeper-values.yaml', 'enableExternalData: true', 'enableExternalData: false'),
    'an extra exempt namespace': ('gatekeeper-values.yaml', 'exemptNamespaces: [kube-system, gatekeeper-system]', 'exemptNamespaces: [kube-system, gatekeeper-system, mt1]'),
    "Ratify's own Cosign verifier left on": ('ratify-values.yaml', 'cosign:\n  enabled: false', 'cosign:\n  enabled: true'),
    'a timeout that does not match': ('ratify-values.yaml', 'validationTimeoutSeconds: 5', 'validationTimeoutSeconds: 3'),
    'prod trusting the dev/test key': ('trust-prod.yaml', '            - provider: release-signing\n', '            - provider: release-signing\n            - provider: devtest-signing\n'),
    'a verifier that calls the public transparency log': ('trust-prod.yaml', 'tLogVerify: false', 'tLogVerify: true'),
    'a verifier that covers any registry': ('trust-devtest.yaml', 'scopes: ["artifactory.kestrel.mil/*"]', 'scopes: ["*"]'),
    'a trusted key that is not P-384': ('trust-prod.yaml', 'MHYwEAYHKoZIzj0CAQYFK4EEACID', 'MFkwEwYHKoZIzj0CAQYIKoZIzj0D'),
    "a trusted key that differs from the gate's copy": ('trust-devtest.yaml', 'MHYwEAYHKoZIzj0CAQYFK4EEACIDYgAEjBei', 'MHYwEAYHKoZIzj0CAQYFK4EEACIDYgAEjBej'),
    'a constraint that only warns': ('constraint.yaml', 'enforcementAction: deny', 'enforcementAction: warn'),
    'an admission rule that only warns': ('policies/constraints/resource-limits.yaml', 'enforcementAction: deny', 'enforcementAction: warn'),
    'an admission rule that skips a team namespace': ('policies/constraints/read-only-root.yaml', 'excludedNamespaces: [kube-system, gatekeeper-system]', 'excludedNamespaces: [kube-system, gatekeeper-system, mt1]'),
    'a signature constraint that skips a third sidecar': ('constraint.yaml', '      - { name: istio-validation,', '      - { name: app, image_prefix: "artifactory.kestrel.mil/" }\n      - { name: istio-validation,'),
    'a registry rule that admits the sidecar from any registry': ('policies/constraints/allowed-registry.yaml', '{ name: istio-proxy, image_prefix: "mcr.microsoft.com/oss/istio/proxyv2:" }', '{ name: istio-proxy, image_prefix: "" }'),
    'a Ratify template that skips init containers entirely': ('ratify-verification-template.yaml', 'c := input.review.object.spec.initContainers[_]; not sidecar(c)]', 'c := input.review.object.spec.initContainers[_]; false]'),
    'a sidecar matched by name alone': ('ratify-verification-template.yaml', '          startswith(c.image, s.image_prefix)\n', ''),
    'an exemption the register does not hold': ('policies/constraints/allowed-registry.yaml', '    exemptions: []',
                                                 "    exemptions: [{image: 'docker.io/x/y@sha256:" + 'c' * 64 + "', decision: CCB-2027-036, expires: '2099-01-01'}]"),
}
check = os.path.join(HERE, 'check.py')
failed = []
for name, (f, old, new) in CASES.items():
    tmp = tempfile.mkdtemp(dir=HERE)
    try:
        for x in FILES:
            shutil.copy(os.path.join(HERE, x), tmp)
        shutil.copytree(os.path.join(HERE, 'policies'), os.path.join(tmp, 'policies'))
        text = open(os.path.join(tmp, f), encoding='utf-8').read()
        assert old in text, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text.replace(old, new, 1))
        r = subprocess.run([sys.executable, check, tmp], capture_output=True, text=True)
    finally:
        shutil.rmtree(tmp)
    failed += [name] if r.returncode == 0 else []
    print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed the check')
print(f'{len(CASES)} broken settings rejected')
