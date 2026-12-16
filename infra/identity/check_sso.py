"""Check KESTREL's single sign-on register. ID-2.3.1 to ID-2.3.3, under AMP Section 8.

The rules:
  (1) Every application in the inventory is federated, reached through a federated
      application, or not federated for a stated reason, and every key the register uses
      is an inventory application listed once.
  (2) Each application federates with the identity provider where it runs: Entra ID in
      the cloud and AD FS in the data center.
  (3) An application uses OIDC unless its entry says why it can only use SAML. Every
      redirect URI and SAML endpoint is exact https, with no wildcard or localhost. A
      browser client is a single-page client in Entra ID, and an AD FS OIDC client names
      its client ID.
  (4) The protocol profile requires the code flow with S256 PKCE and no implicit grant,
      SHA-256 signatures on the response and the assertion, no IdP-initiated sign-on,
      validation of every field ID-2.3.3 names, and a clock skew of five minutes at most.
  (5) An administrative console never shares the user session and asks for a fresh
      sign-in, and admits only privileged groups. An application holding only privileged
      groups is an administrative console.
  (6) Every bundle is in the entitlement catalog, an AD FS application names only
      concrete groups, every privileged group is in the role baseline, and no partner
      bundle is federated, since partners reach only the partner API over mutual TLS.
  (7) Every entry names the library that consumes its tokens or assertions.
  (8) The Entra root and the AD FS role build from this register with its settings, and
      the Entra root's values hold every bundle an Entra application names.
  (9) AMP Section 8 links the register and states the protocol rule.

Run from the repository root: python infra/identity/check_sso.py [register]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
def read(*p): return open(os.path.join(ROOT, *p), encoding='utf-8').read()
def load(*p): return yaml.safe_load(read(*p))

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'sso.yaml'), encoding='utf-8'))
inv = load('infra', 'inventory', 'applications.yaml')['applications']
bundles = {b['id']: b for b in load('infra', 'identity', 'entitlements.yaml')['bundles']}
privileged = {g['group'] for g in load('infra', 'identity', 'roles.yaml')['groups']}
apps = reg.get('applications') or {}
errors = []
URL = re.compile(r'^https://[^*\s]+$')

# (1)
sections = {'applications': apps, 'reached_through': reg.get('reached_through') or {}, 'not_federated': reg.get('not_federated') or {}}
seen = {}
for sec, entries in sections.items():
    for k in entries:
        if k in seen:
            errors.append(f'{k}: listed in both {seen[k]} and {sec}')
        seen[k] = sec
        if k not in inv:
            errors.append(f'{k}: is not an application in the inventory')
for k, rec in inv.items():
    if rec.get('lifecycle') != 'retired' and k not in seen:
        errors.append(f'{k}: the inventory holds it, but the register neither federates it nor says why not')
for k, why in sections['not_federated'].items():
    if not str(why).strip():
        errors.append(f'{k}: not federated with no reason')
for k, r in sections['reached_through'].items():
    if r.get('via') not in apps:
        errors.append(f"{k}: reached through {r.get('via')}, which is not federated")

# (2) to (7)
profile = reg['protocol_profile']
classes = reg['session_classes']
for k, a in apps.items():
    host = str(inv.get(k, {}).get('host', '')).lower()
    want = 'adfs' if 'data center' in host else 'entra'
    if a.get('idp') != want:
        errors.append(f"{k}: runs {'in the data center' if want == 'adfs' else 'in the cloud'}, so it federates with {want}, not {a.get('idp')}")
    if a.get('idp') not in reg['identity_providers']:
        errors.append(f"{k}: names an identity provider the register does not have")
    if a.get('protocol') == 'saml':
        if not a.get('saml_only'):
            errors.append(f'{k}: uses SAML without saying why it cannot use OIDC')
        for f in ('identifier', 'acs'):
            if not URL.match(str(a.get(f, ''))) or 'localhost' in str(a.get(f, '')):
                errors.append(f'{k}: its SAML {f} must be an exact https URL')
    elif a.get('protocol') == 'oidc':
        uris = a.get('redirect_uris') or []
        if not uris or any(not URL.match(u) or 'localhost' in u for u in uris):
            errors.append(f'{k}: every redirect URI must be an exact https URL')
        if a.get('client') not in ('confidential', 'spa'):
            errors.append(f'{k}: its client must be confidential or spa')
        if a.get('client') == 'spa' and a.get('idp') != 'entra':
            errors.append(f'{k}: only Entra ID enforces PKCE on a single-page client')
        if a.get('idp') == 'adfs' and not re.fullmatch(r'[0-9a-f-]{36}', str(a.get('client_id', ''))):
            errors.append(f'{k}: an AD FS OIDC client needs its client ID')
    else:
        errors.append(f"{k}: protocol {a.get('protocol')!r} is neither oidc nor saml")
    cls = classes.get(a.get('session'))
    if not cls:
        errors.append(f"{k}: session {a.get('session')!r} is not a session class")
    if a.get('session') == 'admin' and a.get('bundles'):
        errors.append(f'{k}: an administrative console admits only privileged groups')
    if a.get('privileged_groups') and not a.get('bundles') and a.get('session') != 'admin':
        errors.append(f'{k}: holds only privileged groups, so it is an administrative console')
    if not a.get('bundles') and not a.get('privileged_groups'):
        errors.append(f'{k}: admits no one')
    for b in a.get('bundles') or []:
        if b not in bundles:
            errors.append(f'{k}: bundle {b} is not in the entitlement catalog')
        elif a.get('idp') == 'adfs' and '{' in bundles[b]['group']:
            errors.append(f'{k}: bundle {b} has one group per team, which AD FS cannot name')
        if b.startswith('partner'):
            errors.append(f'{k}: partners reach only the partner API, never single sign-on')
    for g in a.get('privileged_groups') or []:
        if g not in privileged:
            errors.append(f'{k}: {g} is not a group in the role baseline')
    if not a.get('library'):
        errors.append(f'{k}: names no library to consume its tokens')

# (4)
o, s = profile['oidc'], profile['saml']
if o.get('flow') != 'authorization_code' or o.get('pkce') != 'S256' or o.get('implicit_grant') is not False:
    errors.append('OIDC must use the code flow with S256 PKCE and no implicit grant')
if not {'signature', 'issuer', 'audience', 'nonce', 'expiry'} <= set(o.get('validate', [])):
    errors.append('OIDC relying sides must validate the signature, issuer, audience, nonce, and expiry')
if s.get('signature_algorithm') != 'http://www.w3.org/2001/04/xmldsig-more#rsa-sha256' or s.get('signed') != 'MessageAndAssertion':
    errors.append('SAML must sign the response and the assertion with SHA-256')
if not {'signature', 'audience', 'recipient', 'in_response_to', 'validity_window'} <= set(s.get('validate', [])):
    errors.append('SAML relying sides must validate the signature, audience, recipient, InResponseTo, and validity window')
if s.get('idp_initiated') is not False:
    errors.append('no application may accept an unsolicited IdP-initiated assertion')
if max(o.get('max_clock_skew_seconds', 999), s.get('max_clock_skew_seconds', 999)) > 300:
    errors.append('clock skew may be at most five minutes')
if any(str(x).lower() == 'none' or str(x).startswith('HS') for x in o.get('signing_algorithms') or ['none']):
    errors.append('OIDC tokens must be signed with an asymmetric algorithm')

# (5)
adm = classes.get('admin', {})
if adm.get('shared_session') is not False or adm.get('fresh_authentication') is not True:
    errors.append('administrative consoles must not share the session and must ask for a fresh sign-in')

# (8)
tf = re.sub(r'\s+', ' ', read('infra', 'identity', 'entra', 'sso.tf'))
for needle in ('../sso.yaml', 'app_role_assignment_required = true', 'local.sso.protocol_profile.oidc.implicit_grant', 'single_page_application', 'sign_in_frequency_interval = "everyTime"', 'MicrosoftAdminPortals'):
    if needle not in tf:
        errors.append(f'the Entra root must build single sign-on from this register: missing {needle}')
tfvars = read('infra', 'identity', 'entra', 'kestrel.auto.tfvars')
block = tfvars.split('sso_bundle_groups', 1)[1].split('\n}', 1)[0] if 'sso_bundle_groups' in tfvars else ''
have = set(re.findall(r'^\s+([a-z0-9-]+)\s*=', block, re.M))
for k, a in apps.items():
    if a.get('idp') == 'entra':
        for b in a.get('bundles') or []:
            if b not in have:
                errors.append(f"{k}: the Entra root's values have no groups for bundle {b}")
role = load('infra', 'ansible', 'roles', 'adfs_federation', 'defaults', 'main.yml')
tasks = read('infra', 'ansible', 'roles', 'adfs_federation', 'tasks', 'main.yml')
if 'identity/sso.yaml' not in role.get('adfs_federation_register_file', ''):
    errors.append('the AD FS role must read this register')
if role['adfs_federation_saml'].get('SignatureAlgorithm') != s.get('signature_algorithm') or role['adfs_federation_saml'].get('SamlResponseSignature') != s.get('signed'):
    errors.append("the AD FS role's SAML signing must match the protocol profile")
props = role.get('adfs_federation_properties', {})
if props.get('EnableIdPInitiatedSignonPage') is not False or props.get('EnableRelayStateForIdpInitiatedSignOn') is not False:
    errors.append('the AD FS role must turn off IdP-initiated sign-on')
if props.get('SsoLifetime', 10**6) > classes['user']['max_hours'] * 60:
    errors.append("AD FS's single sign-on session must not outlast the user session class")
if 'AlwaysRequireAuthentication' not in tasks or 'GenerateClientSecret' in tasks:
    errors.append('the AD FS role must ask administrative consoles for a fresh sign-in, and its clients use certificates, not secrets')

# (9)
amp = read('tools', 'github', 'wiki', 'Account-Management-Plan.md')
sec8 = amp.split('## 8. SSO and Federation', 1)[1].split('\n## ', 1)[0] if '## 8. SSO and Federation' in amp else ''
if 'infra/identity/sso.yaml' not in sec8:
    errors.append('AMP Section 8 must link the single sign-on register')
if 'OIDC' not in sec8 or 'SAML only' not in sec8:
    errors.append('AMP Section 8 must state that OIDC is the rule and SAML the exception')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
n = {p: sum(1 for a in apps.values() if a['idp'] == p) for p in reg['identity_providers']}
print(f"Single sign-on: {len(apps)} applications federated ({n.get('entra', 0)} with Entra ID, {n.get('adfs', 0)} with AD FS), "
      f"{len(sections['reached_through'])} reached through them, {len(sections['not_federated'])} with no sign-in, "
      f"{sum(1 for a in apps.values() if a['session'] == 'admin')} administrative consoles asking for a fresh sign-in")
