"""Check KESTREL's cryptographic inventory. DA-3.2.1, under NSA advisory PP-26-4956.

The rules:
  (1) Every entry names its use, protocol, product, a known owner, its algorithms, its
      flags, a known status, and its path to CNSA 2.0.
  (2) No entry claimed as CNSA 1.0 or 2.0 uses an algorithm those suites do not approve,
      such as RSA below 3072 bits, DSA, EdDSA, or a curve other than P-384 or P-521.
  (3) Every entry that is residual, below CNSA 1.0, or unverified has a mitigation, and
      every mitigation names its entry, product, algorithm, mission criticality, path, and
      review date.
  (4) Every software and firmware signing entry carries the 2030 CNSA 2.0 deadline, and
      every entry whose use is signing packages or firmware is marked as one.
  (5) The inventory matches what the repository builds: the PKI authorities' keys, the
      vault signing keys' curve, the circuits' DH group, Splunk's TLS curve, and the
      edge's TLS versions.
  (6) Every entry names the module it runs on: an id in fips-modules.yaml, provider, or
      unidentified. The check lists the unidentified ones, and the modules no entry names.

Run from the repository root: python infra/crypto/check_inventory.py [inventory]
"""
import datetime as dt, glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
inv = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'inventory.yaml'), encoding='utf-8'))
tagging = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'tagging.yaml'), encoding='utf-8'))
RATINGS = tagging['tags']['mission-criticality']['allowed']
errors = []

STATUSES = {'cnsa2', 'cnsa1', 'residual', 'below-cnsa1', 'provider', 'unverified'}
NEEDS_MITIGATION = {'residual', 'below-cnsa1', 'unverified'}
ROUTES = {'configure', 'update', 'replace', 'provider'}
FLAGS = set(inv['flags_meaning'])
OWNERS = set(tagging['tags']['owner-team']['allowed'])
NOT_APPROVED = re.compile(r'RSA-(1024|2048)\b|\bDSA\b|EdDSA|Ed25519|X25519|P-256|secp256r1|prime256v1|P-224|group (1|2|5|14|22|23|24)\b')
FIELDS = ('use', 'protocol', 'product', 'module', 'owner', 'key_establishment', 'signature', 'certificate', 'flags', 'status', 'pqc_path')

entries = {e['id']: e for e in inv['entries']}
modules = {m['id'] for m in yaml.safe_load(open(os.path.join(HERE, 'fips-modules.yaml'), encoding='utf-8'))['modules']}
mitigations = {m['id']: m for m in inv['mitigations']}

# (1) to (4) Each entry.
for eid, e in entries.items():
    missing = [f for f in FIELDS if f not in e]
    if missing:
        errors.append(f'{eid}: missing {missing}')
        continue
    if e['owner'] not in OWNERS:
        errors.append(f"{eid}: owner {e['owner']!r} is not a team the tagging framework knows")
    if e['status'] not in STATUSES:
        errors.append(f"{eid}: status {e['status']!r} is not a known status")
    if set(e['flags']) - FLAGS:
        errors.append(f"{eid}: flags {sorted(set(e['flags']) - FLAGS)} are not the advisory's")
    if e['pqc_path'].get('route') not in ROUTES or not e['pqc_path'].get('depends_on'):
        errors.append(f'{eid}: needs a path to CNSA 2.0, with its route and what it depends on')
    algorithms = ' '.join(str(e[f]) for f in ('key_establishment', 'signature', 'certificate'))
    if e['status'] in ('cnsa1', 'cnsa2') and NOT_APPROVED.search(algorithms):
        errors.append(f"{eid}: claims {e['status']} but uses {NOT_APPROVED.search(algorithms).group(0)}")
    if e['status'] in NEEDS_MITIGATION:
        m = mitigations.get(e.get('mitigation'))
        if not m or m.get('entry') != eid:
            errors.append(f"{eid}: is {e['status']}, so it needs a mitigation that names it")
    if e.get('code_signing'):
        if not str(e.get('deadline', '')).startswith('2030'):
            errors.append(f'{eid}: software and firmware signing must carry the 2030 CNSA 2.0 deadline')

for mid, m in mitigations.items():
    if m.get('entry') not in entries:
        errors.append(f"{mid}: names entry {m.get('entry')!r}, which is not in the inventory")
    if not all(m.get(f) for f in ('product', 'algorithm', 'path', 'review_by')) or m.get('mission_criticality') not in RATINGS:
        errors.append(f'{mid}: needs its product, algorithm, mission criticality, path, and review date')
    elif not isinstance(m['review_by'], dt.date):
        errors.append(f'{mid}: review_by must be a date')

signing = [eid for eid, e in entries.items() if re.search(r'(?i)signing (every|dev/test)|counter-signing', e['use']) and not e.get('code_signing')]
for eid in signing:
    errors.append(f'{eid}: signs software or firmware, so it must be marked code_signing')

# (5) The repository's own settings.
pki = yaml.safe_load(open(os.path.join(HERE, 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))
size = {a['id']: a['key'] for a in pki['authorities']}
expect = {'pki-root': f"RSA-{size['kestrel-root-ca'].get('size')}", 'pki-issuing': f"RSA-{size['kestrel-issuing-ca-1'].get('size')}",
          'mesh-ca': f"ECDSA {size['kestrel-mesh-ca'].get('curve')}"}
for eid, want in expect.items():
    if eid in entries and entries[eid]['signature'] != want:
        errors.append(f"{eid}: the PKI profiles say {want}, the inventory says {entries[eid]['signature']}")
kv = open(os.path.join(INFRA, 'landing-zone', 'modules', 'key-vault', 'main.tf'), encoding='utf-8').read()
curve = re.search(r'curve\s*=\s*each\.value\.type == "EC-HSM" \? "(P-\d+)"', kv).group(1)
for eid in ('release-signing', 'devtest-signing'):
    if eid in entries and entries[eid]['signature'] != f'ECDSA {curve}':
        errors.append(f"{eid}: the vault generates {curve} keys, the inventory says {entries[eid]['signature']}")
hybrid = yaml.safe_load(open(os.path.join(INFRA, 'network', 'hybrid-connectivity.yaml'), encoding='utf-8'))
if hybrid['tunnel_profile']['dh_group'] not in (20, 21) or hybrid['tunnel_profile']['pfs_group'] not in (20, 21):
    errors.append('the circuits must use DH group 20 or 21, P-384 or P-521')
splunk = yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'platform.yaml'), encoding='utf-8'))
if splunk['tls'].get('ecdh_curves') != 'secp384r1' and entries.get('splunk-forwarding', {}).get('status') == 'cnsa1':
    errors.append('splunk-forwarding: claims CNSA 1.0, but Splunk is not limited to P-384')
# SSH may claim CNSA 1.0 only while the hardening role keeps it to AES-256, SHA-512, and
# P-384 or 4096-bit and larger Diffie-Hellman groups. DA-2.3.2.
ssh = yaml.safe_load(open(os.path.join(INFRA, 'ansible', 'roles', 'remote_access_hardening', 'defaults', 'main.yml'), encoding='utf-8'))
ssh_ok = (set(ssh['remote_access_hardening_ssh_ciphers']) <= {'AES-256-GCM', 'AES-256-CTR'}
          and set(ssh['remote_access_hardening_ssh_macs']) <= {'HMAC-SHA2-512', 'HMAC-SHA2-384'}
          and set(ssh['remote_access_hardening_ssh_groups']) <= {'SECP384R1', 'FFDHE-4096', 'FFDHE-6144', 'FFDHE-8192'}
          and ssh['remote_access_hardening_crypto_policy'].startswith('FIPS:'))
if entries.get('rhel-ssh', {}).get('status') in ('cnsa1', 'cnsa2') and not ssh_ok:
    errors.append('rhel-ssh: claims CNSA, but the remote_access_hardening role allows more than CNSA 1.0')
edge = open(os.path.join(INFRA, 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
if 'tls = "1.2"' in edge and 'edge-tls-partner' not in entries:
    errors.append('the edge holds an application at TLS 1.2, which the inventory must record')

# (6) Each entry's module, and each module's entries.
named = set()
for eid, e in entries.items():
    mods = e.get('module')
    mods = mods if isinstance(mods, list) else [mods]
    for m in mods:
        if m not in modules | {'provider', 'unidentified'}:
            errors.append(f'{eid}: module {m!r} is not in fips-modules.yaml')
        named.add(m)
unidentified = sorted(eid for eid, e in entries.items() if 'unidentified' in (e['module'] if isinstance(e['module'], list) else [e['module']]))

if errors:
    print('\n'.join(errors))
    sys.exit(1)
counts = {s: sum(1 for e in entries.values() if e['status'] == s) for s in sorted(STATUSES)}
print(f"{len(entries)} cryptographic uses inventoried, {dict((k, v) for k, v in counts.items() if v)}, "
      f"{len(mitigations)} mitigations, each matching what the repository builds")
print(f"{len(unidentified)} run on a module not yet identified, for DA-3.1.3: {', '.join(unidentified)}")
print(f"modules in fips-modules.yaml that no entry names yet: {', '.join(sorted(modules - named))}")
