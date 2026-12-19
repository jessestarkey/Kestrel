"""Prove external_services_gate.py refuses a release that calls an unregistered provider service.

Run from the repository root: python infra/pipeline/scripts/test_external_services_gate.py
"""
import os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import external_services_gate as G  # noqa: E402

ROOT = G.ROOT
KNOWN = G.endpoints(G.load(os.path.join(ROOT, 'infra', 'inventory', 'external-services.yaml')),
                    G.load(os.path.join(ROOT, 'infra', 'network', 'private-endpoints.yaml')))
OAI = 'oai-kestrel-ml-prod.cognitiveservices.azure.us'
SQL = 'sql-kestrel-mt1-prod.database.usgovcloudapi.net'

tmp = tempfile.mkdtemp()
try:
    with open(os.path.join(tmp, 'values.yaml'), 'w', encoding='utf-8') as f:
        f.write(f'model:\n  endpoint: https://{OAI}/openai\nauth:\n  authority: https://login.microsoftonline.us/tenant\nother: https://example.org\n')
    found = G.provider_hosts(tmp)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

CASES = [
    ('the configuration yields only the provider service host', found, {OAI}),
    ('a registered consumer passes', G.judge('analyst-assistant', found, KNOWN), []),
    ('an alias of the consumer is not assumed', bool(G.judge('cloud-detection', {OAI}, KNOWN)), True),
    ('a service the application is not registered for is refused', bool(G.judge('analyst-assistant', {SQL}, KNOWN)), True),
    ('an unregistered provider host is refused', bool(G.judge('analyst-assistant', {'newstore.blob.core.usgovcloudapi.net'}, KNOWN)), True),
    ('a sign-in host is left to Identity', G.judge('alert-triage', {'login.microsoftonline.us'}, KNOWN), []),
]
failed = [n for n, got, want in CASES if got != want]
for n, got, want in CASES:
    print(f"{'ok' if got == want else 'FAIL'}: {n}")
if failed:
    sys.exit(f'{len(failed)} cases failed')
print(f'{len(CASES)} cases passed')
