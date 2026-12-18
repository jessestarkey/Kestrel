"""Check the hubs' outbound TLS inspection. NE-2.4.8.

The rules:
  (1) Every allow rule that reaches outside over ssl is listed exactly once, as decrypted
      or as exempt, and every listed name is such a rule.
  (2) Every exemption gives a reason of a class the program accepts: the far end
      authenticates the client by certificate, or the destination's owner asks that its
      traffic not be decrypted.
  (3) Workload mutual TLS inside KESTREL is exempt, by a named rule with its reason.
  (4) The profile refuses expired, untrusted, unknown, and timed-out server certificates,
      unsupported versions and ciphers, a name mismatch, and sessions it cannot inspect
      for lack of resources or because the server asks for a client certificate.
  (5) The profile holds the KMP's TLS baseline: TLS 1.2 or later, ECDHE key exchange,
      AES-GCM, and SHA-2, with no 3DES, RC4, CBC suites, MD5, or SHA-1.
  (6) Each hub's forward trust authority is a KESTREL intermediate the root issues, held
      on that hub pair, and alerted before it expires.

Run from the repository root: python infra/network/check_decryption.py [path-to-rulebase]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
rb = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
pki = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'crypto', 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))
mon = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'crypto', 'pki', 'monitoring.yaml'), encoding='utf-8'))
dx = rb.get('decryption') or {}
errors = []

CLASSES = {'client-authentication', 'owner-guidance'}
BLOCK = ['block_expired_certificate', 'block_untrusted_issuer', 'block_unknown_cert', 'block_timeout_cert',
         'block_unsupported_version', 'block_unsupported_cipher', 'block_if_sni_mismatch', 'block_if_no_resource',
         'block_client_cert']
WANT = {'keyxchg_algo_ecdhe': True, 'enc_algo_aes_128_gcm': True, 'enc_algo_aes_256_gcm': True,
        'auth_algo_sha256': True, 'auth_algo_sha384': True}
REFUSE = ['keyxchg_algo_rsa', 'keyxchg_algo_dhe', 'enc_algo_3des', 'enc_algo_rc4', 'enc_algo_aes_128_cbc',
          'enc_algo_aes_256_cbc', 'auth_algo_md5', 'auth_algo_sha1']

# (1) Coverage.
outbound = {r['name'] for r in rb['rules']
            if r['action'] == 'allow' and 'outside' in r['to'] and 'ssl' in r['applications']}
decrypt = dx.get('decrypt') or []
exempt = [x.get('rule') for x in dx.get('exempt') or []]
listed = decrypt + exempt
for n in sorted(outbound):
    if listed.count(n) != 1:
        errors.append(f'{n}: reaches outside over ssl, so it must be listed once as decrypted or exempt, not {listed.count(n)} times')
for n in sorted(set(listed) - outbound):
    errors.append(f'{n}: is listed for decryption, but no allow rule reaches outside over ssl by that name')

# (2) Exemptions.
for x in dx.get('exempt') or []:
    if x.get('class') not in CLASSES:
        errors.append(f"{x.get('rule')}: an exemption's class is one of {sorted(CLASSES)}")
    if not x.get('reason'):
        errors.append(f"{x.get('rule')}: an exemption needs its reason")

# (3) The workload exemption.
w = dx.get('workload_exemption') or {}
if not w.get('name') or not w.get('reason'):
    errors.append('workload mutual TLS must be exempt by a named rule with its reason')

# (4) and (5) The profile.
prof = dx.get('profile') or {}
fp, proto = prof.get('forward_proxy') or {}, prof.get('protocol') or {}
for k in BLOCK:
    if fp.get(k) is not True:
        errors.append(f'profile: {k} must be on')
if proto.get('min_version') not in ('tls1-2', 'tls1-3'):
    errors.append('profile: the minimum version must be TLS 1.2 or later')
for k, v in WANT.items():
    if proto.get(k) is not v:
        errors.append(f'profile: {k} must be on')
for k in REFUSE:
    if proto.get(k) is not False:
        errors.append(f'profile: {k} must be off')

# (6) The forward trust authorities.
cas = {a['id']: a for a in pki['authorities']}
root = next((a for a in cas.values() if a['kind'] == 'root'), {})
alerted = {a['authority'] for a in mon['authority_alerts']}
ft = dx.get('forward_trust') or {}
if set(ft) != {'cloud-hub', 'datacenter-hub'}:
    errors.append('each hub pair needs its own forward trust authority')
if len(set(ft.values())) != len(ft):
    errors.append('the hub pairs may not share a forward trust authority')
for hub, ca in ft.items():
    a = cas.get(ca)
    if not a:
        errors.append(f'{hub}: {ca} is not one of KESTREL\'s authorities')
        continue
    if a['kind'] != 'intermediate' or ca not in root.get('issues', []):
        errors.append(f'{hub}: {ca} must be an intermediate the root issues')
    if 'pair' not in a.get('held_in', '') or ('cloud' in hub) != ('cloud hub' in a.get('held_in', '')):
        errors.append(f'{hub}: {ca} must be held on its own hub pair')
    if ca not in alerted:
        errors.append(f'{hub}: {ca} has no expiry alert')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Outbound TLS: {len(decrypt)} rules decrypted, {len(exempt)} exempt with reasons, workload mutual TLS exempt, '
      f'and each hub signs with its own forward trust authority')
