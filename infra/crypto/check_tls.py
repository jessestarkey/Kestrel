"""Check that every TLS setting in the repository matches KMP Section 1. DA-2.2.1 to DA-2.2.3.

The rules:
  (1) The edge's TLS 1.2 suites are exactly the KMP's TLS 1.2 suites, and every edge
      listener policy starts at TLS 1.2 or 1.3.
  (2) Splunk's listeners and forwarders use TLS 1.2 or later, only the KMP's suites, and
      P-384 alone.
  (3) Every Istio gateway server that terminates TLS starts at TLS 1.2 or 1.3 and offers
      only the KMP's TLS 1.2 suites.
  (4) Every storage, SQL, and Event Hub minimum in OpenTofu is TLS 1.2 or later, every
      storage account refuses plain HTTP, and every PostgreSQL root requires TLS 1.2 or later.
  (5) The workload namespace baseline joins the mesh revision the clusters run and
      requires STRICT mutual TLS.

Run from the repository root: python infra/crypto/check_tls.py [repository-root]
"""
import glob, os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
errors = []


def read(*parts):
    return open(os.path.join(ROOT, *parts), encoding='utf-8').read()


def iana(openssl):
    # ECDHE-ECDSA-AES256-GCM-SHA384 to TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384
    m = re.fullmatch(r'ECDHE-(ECDSA|RSA)-AES(\d+)-GCM-(SHA\d+)', openssl)
    return f'TLS_ECDHE_{m[1]}_WITH_AES_{m[2]}_GCM_{m[3]}' if m else openssl


kmp = read('tools', 'github', 'wiki', 'Key-Management-Plan.md')
row = re.search(r'^\| TLS 1\.2 \|([^\n]+)$', kmp, re.M)
KMP12 = set(re.findall(r'TLS_[A-Z0-9_]+', row[1])) if row else set()
if not KMP12:
    errors.append('KMP Section 1: no TLS 1.2 suites found')

# (1) The edge.
edge = read('infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars')
suites = set(re.findall(r'"(TLS_[A-Z0-9_]+)"', re.search(r'cipher_suites\s*=\s*\[([^\]]*)\]', edge, re.S)[1]))
if suites != KMP12:
    errors.append(f'edge: its TLS 1.2 suites {sorted(suites)} must be the KMP\'s {sorted(KMP12)}')
for v in re.findall(r'min_protocol_version\s*=\s*"([^"]+)"', read('infra', 'landing-zone', 'edge', 'main.tf')):
    if v not in ('TLSv1_2', 'TLSv1_3'):
        errors.append(f'edge: a listener policy starts at {v}, below TLS 1.2')

# (2) Splunk.
tls = yaml.safe_load(read('infra', 'splunk', 'platform.yaml')).get('tls', {})
if tls.get('version') not in ('tls1.2', 'tls1.3'):
    errors.append(f"splunk: TLS version {tls.get('version')} is below TLS 1.2")
bad = {iana(c) for c in str(tls.get('cipher_suite', '')).split(':')} - KMP12
if bad or not tls.get('cipher_suite'):
    errors.append(f'splunk: suites outside the KMP, {sorted(bad)}')
if tls.get('ecdh_curves') != 'secp384r1':
    errors.append('splunk: P-384 must be the only curve')

# (3) Istio gateways.
gateways = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'infra', 'kubernetes', '**', '*.yaml'), recursive=True)):
    for d in yaml.safe_load_all(open(f, encoding='utf-8')):
        if not d or d.get('kind') != 'Gateway' or not str(d.get('apiVersion', '')).startswith('networking.istio.io'):
            continue
        for s in d['spec'].get('servers', []):
            t = s.get('tls')
            if not t or t.get('mode') == 'PASSTHROUGH' or t.get('httpsRedirect'):
                continue
            gateways += 1
            name = f"{os.path.relpath(f, ROOT)}: {d['metadata']['name']}"
            if t.get('minProtocolVersion') not in ('TLSV1_2', 'TLSV1_3'):
                errors.append(f'{name}: must start at TLS 1.2 or 1.3')
            cs = {iana(c) for c in t.get('cipherSuites', [])}
            if not cs or cs - KMP12:
                errors.append(f'{name}: must offer only the KMP\'s TLS 1.2 suites')

# (4) Azure data services in OpenTofu.
stores = pg_roots = 0
for f in sorted(glob.glob(os.path.join(ROOT, 'infra', 'landing-zone', '**', '*.tf'), recursive=True)):
    if '.terraform' in f:
        continue
    text = open(f, encoding='utf-8').read()
    rel = os.path.relpath(f, ROOT)
    # A root that builds PostgreSQL servers must require TLS and set its floor at 1.2 or later.
    if 'resource "azurerm_postgresql_flexible_server" ' in text:
        pg_roots += 1
        floor = re.search(r'name = "ssl_min_protocol_version", value = "([^"]+)"', text)
        if not re.search(r'name = "require_secure_transport", value = "on"', text):
            errors.append(f'{rel}: PostgreSQL must set require_secure_transport to on')
        if not floor or floor[1] not in ('TLSv1.2', 'TLSv1.3'):
            errors.append(f'{rel}: PostgreSQL must set ssl_min_protocol_version to TLSv1.2 or later')
    for v in re.findall(r'^\s*min(?:imum)?_tls_version\s*=\s*"([^"]+)"', text, re.M):
        if v not in ('TLS1_2', 'TLS1_3', '1.2', '1.3'):
            errors.append(f'{rel}: a minimum TLS version of {v}')
    for block in re.findall(r'resource "azurerm_storage_account" "[^"]+" \{(.*?)\n\}', text, re.S):
        stores += 1
        if not re.search(r'^\s*https_traffic_only_enabled\s*=\s*true', block, re.M):
            errors.append(f'{rel}: a storage account must set https_traffic_only_enabled = true')

# (5) The mesh.
revision = re.search(r'^mesh_revision\s*=\s*"([^"]+)"', read('infra', 'landing-zone', 'spokes', 'common.tfvars'), re.M)
docs = [d for d in yaml.safe_load_all(read('infra', 'kubernetes', 'baseline', 'namespace.yaml')) if d]
ns = [d for d in docs if d['kind'] == 'Namespace']
if not revision or not ns or ns[0]['metadata'].get('labels', {}).get('istio.io/rev') != revision[1]:
    errors.append('baseline: the namespace must join the mesh revision in common.tfvars')
pa = [d for d in docs if d['kind'] == 'PeerAuthentication']
if len(pa) != 1 or pa[0]['spec'].get('mtls', {}).get('mode') != 'STRICT' or pa[0]['spec'].get('portLevelMtls'):
    errors.append('baseline: one PeerAuthentication must require STRICT mutual TLS on every port')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'The edge, Splunk, {gateways} gateway server{'s' * (gateways != 1)}, {stores} storage accounts, and {pg_roots} PostgreSQL root{'s' * (pg_roots != 1)} match the KMP\'s TLS baseline, '
      f'and the namespace baseline joins mesh revision {revision[1]} with STRICT mutual TLS')
