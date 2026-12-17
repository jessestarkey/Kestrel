"""Test the Confluence check against broken copies of the repository.

Run from the repository root: python infra/kubernetes/confluence/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CF = 'infra/kubernetes/confluence/'
V, S = CF + 'values.yaml', CF + 'storage.yaml'
FILES = [V, S, 'infra/identity/workloads.yaml', 'infra/landing-zone/spokes/plat-prod.tfvars',
         'infra/landing-zone/databases/kestrel.auto.tfvars', 'infra/landing-zone/file-shares/kestrel.auto.tfvars',
         'infra/kubernetes/certificates/confluence.yaml', 'infra/landing-zone/edge/kestrel.auto.tfvars']
R, E = 'infra/kubernetes/certificates/confluence.yaml', 'infra/landing-zone/edge/kestrel.auto.tfvars'
CHECK = os.path.join(HERE, 'check.py')
CASES = {
    'an image pulled straight from Docker Hub': (V, 'repository: artifactory.kestrel.mil/dockerhub/atlassian/confluence', 'repository: atlassian/confluence'),
    'an image by tag alone': (V, 'tag: "10.2.22@sha256:17a530bd67a66797174965e4980518883c576b9b08be7f701051527426433b24"', 'tag: "10.2.22"'),
    'Confluence 9.2, without OAuth 2.0 links': (V, 'tag: "10.2.22@', 'tag: "9.2.22@'),
    'a sidecar image by tag': (V, 'clamav:1.5.5-debian@sha256:486d0e5f2f54efe773304043ea26b74b1e4d64d7d22c54b32e596ad3634c58fd', 'clamav:1.5.5-debian'),
    'a connection that trusts any certificate': (V, 'sslmode=verify-full', 'sslmode=require'),
    'another database server': (V, '//psql-kestrel-confluence.', '//psql-kestrel-dtrack.'),
    'a shared home on another account': (S, 'storageAccount: stkestrelconfhomeva', 'storageAccount: stkestrelevidenceva'),
    'an unencrypted NFS mount': (S, 'encryptInTransit: "true"', 'encryptInTransit: "false"'),
    'a secret read without a grant': ('infra/identity/workloads.yaml', '      - { spoke: plat-prod, kind: secret, name: confluence-license, role: Key Vault Secrets User }\n', ''),
    'a secret the vault does not hold': ('infra/landing-zone/spokes/plat-prod.tfvars', '  confluence-license          = ', '  confluence-licence          = '),
    'secrets read through another identity': (S, 'clientID: "00000000-0000-0000-0000-000000000219"', 'clientID: "00000000-0000-0000-0000-000000000731"'),
    'non-expiring tokens allowed': (V, '-Datlassian.pats.eternal.tokens.enabled=false', '-Datlassian.pats.eternal.tokens.enabled=true'),
    'tokens lasting a year': (V, '-Datlassian.pats.max.tokens.expiry.days=90', '-Datlassian.pats.max.tokens.expiry.days=365'),
    'Confluence on its default port': (V, '    http: 8080', '    http: 8090'),
    'analytics left on': (V, '  analytics:\n    enabled: false', '  analytics:\n    enabled: true'),
    'Synchrony turned on': (V, 'synchrony:\n  enabled: false', 'synchrony:\n  enabled: true'),
    'a proxy host the edge does not serve': (V, '  host: confluence.kestrel.mil', '  host: wiki.kestrel.mil'),
    'an Ingress of its own': (V, '  create: false\n  host: confluence.kestrel.mil', '  create: true\n  host: confluence.kestrel.mil'),
    'no edge listener for Confluence': (E, '  confluence   = { host', '  wiki         = { host'),
    'a gateway for another host': (R, '      hosts:\n        - confluence.plat-prod.az.kestrel.mil', '      hosts:\n        - servicedesk.plat-prod.az.kestrel.mil'),
    'a route to another service': (R, 'host: confluence.confluence.svc.cluster.local', 'host: servicedesk.service-desk.svc.cluster.local'),
    'a route to the clustering port': (R, '              number: 80', '              number: 5701'),
}


def run(root):
    return subprocess.run([sys.executable, CHECK, root], capture_output=True, text=True).returncode != 0


if run(ROOT):
    sys.exit('the repository itself fails the check')
failed = []
for name, (f, old, new) in CASES.items():
    tmp = tempfile.mkdtemp()
    try:
        for x in FILES:
            os.makedirs(os.path.dirname(os.path.join(tmp, x)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, x), os.path.join(tmp, x))
        text = open(os.path.join(tmp, f), encoding='utf-8').read()
        assert old in text, f'{name}: the case no longer matches {f}'
        open(os.path.join(tmp, f), 'w', encoding='utf-8').write(text.replace(old, new, 1))
        rejected = run(tmp)
    finally:
        shutil.rmtree(tmp)
    failed += [] if rejected else [name]
    print(f"{'rejected' if rejected else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken settings passed')
print(f'{len(CASES)} broken settings rejected')
