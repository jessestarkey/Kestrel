"""Check KESTREL's certificate trust store and external users. ID-1.2.1, ID-1.2.2, ID-1.2.4,
ID-1.2.5, and ID-1.2.6, under AMP Sections 1 and 2.

The rules:
  (1) Every Phase 1 authority is a root or intermediate with a subject key identifier, a
      hash, an http CRL, and an expiry after the demo clock. DoD PKI authorities serve all
      users, ECA authorities only vendors, and KESTREL's own authority only the
      break-glass accounts. Partners have no authority before Phase 3.
  (2) Revocation requires a CRL. Only an offline KESTREL authority may be exempt, and its
      CRL matches the program PKI's. Every root the program PKI trusts for sign-in is in
      the trust store.
  (3) The cloud break-glass certificate account names the break-glass authority.
  (4) Each external population's credential is an authentication strength, and its
      sign-in group is the one the authentication policy gives it.
  (5) Vendor accounts last at most 30 days, are reviewed monthly by their sponsor, lose
      access no one re-attests, sit in an OU the directory builds, and have the vendor
      pool's approver as sponsor. Their binding is the subject key identifier.
  (6) The Entra root and the vendor account playbook read this register, and the
      playbook enforces the expiry and the binding.
  (7) The AMP names every ECA authority in its Appendix and links the register from
      Sections 1 and 2.

Run from the repository root: python infra/identity/check_external_trust.py [register]
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def load(*p): return yaml.safe_load(read(*p))

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'external-trust.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])
errors = []
SCOPE = {'DoD PKI': 'all', 'ECA': 'vendor_users', 'KESTREL PKI': 'break_glass'}

# (1)
anchors = reg['anchors']
live = {k: a for k, a in anchors.items() if a.get('phase') == 1}
for k, a in live.items():
    if a.get('role') not in ('root', 'intermediate'):
        errors.append(f'{k}: role must be root or intermediate')
    if not a.get('ski') or not a.get('sha256'):
        errors.append(f'{k}: needs a subject key identifier and a hash')
    if not str(a.get('crl', '')).startswith('http://'):
        errors.append(f'{k}: needs an http CRL Entra ID can fetch')
    if dt.date.fromisoformat(str(a.get('expires'))) <= clock:
        errors.append(f'{k}: expired on {a.get("expires")}')
    if SCOPE.get(a.get('pki')) != a.get('scope'):
        errors.append(f"{k}: a {a.get('pki')} authority must be scoped to {SCOPE.get(a.get('pki'))}, not {a.get('scope')}")
if not any(a['pki'] == 'ECA' and a['role'] == 'root' for a in live.values()):
    errors.append('the ECA root must be in the trust store')
if reg['partners'].get('anchors') or reg['partners'].get('phase') != 3:
    errors.append('partner authorities join in Phase 3, under their memoranda of agreement')

# (2)
rev = reg['revocation']
if rev.get('method') != 'crl' or rev.get('require_crl') is not True:
    errors.append('certificate sign-in must require a CRL')
pki_doc = load('infra', 'crypto', 'pki', 'certificate-profiles.yaml')
profiles = {c['id']: c for c in pki_doc['authorities']}
for k in rev.get('exempt', []):
    a, p = anchors.get(k, {}), profiles.get(k, {})
    if a.get('pki') != 'KESTREL PKI' or p.get('online') is not False:
        errors.append(f'{k}: only an offline KESTREL authority may be exempt from the CRL check')
    elif a.get('crl') != p.get('crl_url'):
        errors.append(f"{k}: its CRL must match the program PKI's, {p.get('crl_url')}")

subjects = {a['subject'] for a in live.values()}
for x in pki_doc['external_anchors']:
    if 'user authentication' in x['trusted_for'] or any('authentication' in t for t in x['trusted_for']):
        for name in x['anchors']:
            if not name.startswith('each ') and name not in subjects:
                errors.append(f"{name}: the program PKI trusts it for sign-in, so it must be in the trust store")

# (3)
bg = load('infra', 'identity', 'break-glass.yaml')
issuers = {acc.get('issuer') for s in bg['sets'] for acc in s.get('accounts', []) if acc.get('authenticator') == 'certificate'}
for i in issuers:
    if i not in live or live[i]['scope'] != 'break_glass':
        errors.append(f'the break-glass certificate issuer {i} must be a trust anchor scoped to the break-glass accounts')

# (4)
auth = load('infra', 'identity', 'authentication.yaml')
groups = {p['id']: p.get('group') for p in auth['populations']}
for k, u in reg['external_users'].items():
    if u['credential'] not in auth['strengths']:
        errors.append(f"{k}: credential {u['credential']} is not an authentication strength")
    if groups.get(k) != u['sign_in_group']:
        errors.append(f"{k}: sign-in group {u['sign_in_group']} is not the authentication policy's {groups.get(k)}")
    r = u.get('review', {})
    if r.get('frequency') != 'monthly' or r.get('reviewer') != 'sponsor' or r.get('on_no_decision') != 'removeAccess':
        errors.append(f'{k}: the sponsor must review monthly, and access no one re-attests must be removed')

# (5)
v = reg['external_users']['vendors']
if not 0 < v.get('max_days', 0) <= 30:
    errors.append('vendor accounts must last at most 30 days')
if v.get('binding') != 'SubjectKeyIdentifier' or not any(b['field'] == 'SubjectKeyIdentifier' for b in reg['bindings']):
    errors.append('vendor certificates must bind on their subject key identifier')
pool = next(p for p in load('infra', 'identity', 'entitlements.yaml')['cloud_only']['packages'] if p['pool'] == 'vendor')
if v.get('sponsor') != pool['approver']:
    errors.append(f"the vendor sponsor must be the vendor pool's approver, {pool['approver']}")
ous = load('infra', 'ansible', 'roles', 'ad_structure', 'defaults', 'main.yml')['ad_structure_other']
leaf, parent = [x[3:] for x in v['ou'].split(',')[:2]]
if not any(o['name'] == leaf and o.get('parent') == parent for o in ous):
    errors.append(f"the directory structure must build {v['ou']}")

# (6)
tf = read('infra', 'identity', 'entra', 'external-trust.tf')
if '../external-trust.yaml' not in tf or 'local.vendors.max_days' not in tf or 'local.vendors.review.frequency' not in tf:
    errors.append('the Entra root must build the trust store and vendor package from this register')
pb = read('infra', 'ansible', 'create-vendor-account.yml')
if 'identity/external-trust.yaml' not in pb or 'vendors.max_days' not in pb or 'X509:<SKI>' not in pb or 'Manager = $sponsorDn' not in pb:
    errors.append("the vendor account playbook must read this register, cap the expiry, bind the certificate, and name the sponsor")

# (7)
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
appendix = amp.split('**Approved External Certificate Authorities**', 1)[1].split('\n\n', 1)[0]
for k, a in live.items():
    if a['pki'] == 'ECA' and a['subject'] not in appendix:
        errors.append(f"the AMP Appendix must name {a['subject']}")
for n in ('## 1. Identity Proofing', '## 2. Authentication Policy'):
    if 'infra/identity/external-trust.yaml' not in amp.split(n, 1)[1].split('\n## ', 1)[0]:
        errors.append(f'AMP {n[3:]} must link the external trust register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"External trust: {len(live)} Phase 1 authorities each scoped and CRL-checked, {len(rev.get('exempt', []))} offline exemption, "
      f"and vendor accounts sponsored, bound to one certificate, capped at {v['max_days']} days, and reviewed monthly")
