"""Check the person credential register. ID-2.2.1 to ID-2.2.4.

The rules:
  (1) KESTREL issues no card. Every anchor and issuing authority the register names is a
      DoD PKI entry in the trust store, and the strength it names exists. What waits on
      DoD PKI is recorded.
  (2) A card binds to the domain by a strong mapping the domain controllers require, and
      to Entra ID by the trust store's first binding. The binding playbook writes both.
  (3) Only DoD identity authorities sit in NTAuth, never KESTREL's own.
  (4) Every revocation case removes the binding within 24 hours, a compromise or loss
      within one, and the revocation playbook ends the cloud sessions.
  (5) The degraded procedures end in break-glass, and AMP Section 2 states them.
  (6) Entra ID requires the CRL, the domain controllers never ignore an unknown status,
      and the revocation endpoints are in the firewall's revocation category.

Run from the repository root: python infra/identity/check_credentials.py [credentials.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'credentials.yaml'), encoding='utf-8'))
trust = yaml.safe_load(read('infra', 'identity', 'external-trust.yaml'))
auth = yaml.safe_load(read('infra', 'identity', 'authentication.yaml'))
tier0 = yaml.safe_load(read('infra', 'identity', 'tier0.yaml'))
rules = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
errors = []

# (1)
iss = reg['issuance']
if iss['issued_by_kestrel'] or iss['issuer'] != 'DoD PKI':
    errors.append('issuance: DoD PKI issues every CAC, and KESTREL issues none')
for key in iss['anchors'] + iss['issuing']:
    a = trust['anchors'].get(key)
    if not a or a['pki'] != 'DoD PKI':
        errors.append(f'issuance: {key} is not a DoD PKI entry in the trust store')
for key in iss['anchors']:
    if trust['anchors'].get(key, {}).get('role') != 'root':
        errors.append(f'issuance: anchor {key} is not a root')
if iss['strength'] not in auth['strengths'] or not auth['strengths'][iss['strength']]['policy_oids']:
    errors.append('issuance: the strength must exist and name the policy OIDs a card asserts')
if not iss.get('waits_on_dod_pki'):
    errors.append('issuance: record what waits on DoD PKI')

# (2)
b = iss['binding']
if b['directory'] not in ('X509IssuerSerialNumber', 'X509SKI', 'X509SHA1PublicKey'):
    errors.append(f"binding: {b['directory']} is not a strong mapping, so full enforcement refuses it")
values = {r['name']: r['data'] for r in tier0['directory']['registry']}
if values.get('StrongCertificateBindingEnforcement') != 2:
    errors.append('binding: the domain controllers must require a strong mapping')
first = min(trust['bindings'], key=lambda x: x['priority'])
if b['entra'] != first['field']:
    errors.append(f"binding: Entra ID binds a card on {first['field']}, not {b['entra']}")
bind = read('infra', 'ansible', b['playbook'])
for needle in ('X509:<I>', '<SR>', 'X509:<PN>', 'RevocationMode', 'CertificatePolicy'):
    if needle not in bind:
        errors.append(f"binding: {b['playbook']} does not use {needle}")
if b['cards_per_account'] != 1:
    errors.append('binding: an account holds one current card')

# (3)
for key in reg['ntauth']:
    if trust['anchors'].get(key, {}).get('pki') != 'DoD PKI' or key in iss['anchors']:
        errors.append(f'ntauth: {key} is not a DoD identity issuing authority')
if 'ntauth_certificates' not in read('infra', 'ansible', 'configure-cac-logon.yml'):
    errors.append('ntauth: configure-cac-logon.yml does not set the store')

# (4)
rev = reg['revocation']
for c in rev['cases']:
    limit = 1 if any(w in c['case'] for w in ('lost', 'compromise')) else 24
    if c['unbind_within_hours'] > limit:
        errors.append(f"revocation: {c['case']} must remove the binding within {limit} hours")
    if not c.get('dod_action'):
        errors.append(f"revocation: {c['case']} names no DoD action")
if not rev['revoke_sessions'] or 'revokeSignInSessions' not in read('infra', 'ansible', rev['playbook']):
    errors.append('revocation: removing a binding must end the account\'s cloud sessions')
if not reg['renewal']['rebind_on_reissue']:
    errors.append('renewal: a reissued card must be bound again')

# (5)
if not any('Break-glass' in d['action'] for d in reg['degraded']):
    errors.append('degraded: an outage longer than the cached data must fall to break-glass')
sec2 = amp.split('## 2. ')[1].split('\n## ')[0] if '## 2. ' in amp else ''
for needle in ('**Degraded revocation checking.**', 'CAC PIN reset workstation', 'no alternate credential'):
    if needle not in sec2:
        errors.append(f'AMP Section 2 does not state {needle!r}')

# (6)
status = {s['relying_party']: s for s in reg['status']}
if status.get('Entra ID certificate-based authentication', {}).get('source') != 'crl' or not trust['revocation']['require_crl']:
    errors.append('status: Entra ID must require each authority\'s CRL')
for k in reg['kdc_revocation']:
    if k['name'] == 'UseCachedCRLOnlyAndIgnoreRevocationUnknownErrors' and k['data'] != 0:
        errors.append('status: the domain controllers must not ignore an unknown revocation status')
allowed = set(rules['url_categories']['kestrel-revocation']['urls'])
if not set(reg['revocation_endpoints']) <= allowed:
    errors.append('status: the revocation endpoints must be in the firewall\'s revocation category')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Credentials: CACs from {len(iss['issuing'])} DoD identity authorities, bound by {b['directory']} and {b['entra']}, "
      f"{len(rev['cases'])} revocation cases, {len(reg['degraded'])} degraded procedures, and {len(reg['status'])} status sources")
