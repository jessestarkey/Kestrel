"""Check KESTREL's image signing and signature admission. AP-2.13.1 to AP-2.13.3.

The rules:
  (1) Gatekeeper calls Ratify through external data, fails closed, exempts only
      kube-system and gatekeeper-system, and waits as long as Ratify's timeout.
  (2) Ratify's chart verifiers are off, so only the verifier declared here runs, and its
      Gatekeeper version matches the Gatekeeper installed.
  (3) The prod cluster trusts only the release key, and the dev/test clusters trust the
      dev/test and release keys. Each trusted key is an EC P-384 public key and nothing
      more, and names a signing key its spoke's Key Vault holds as an HSM key.
  (4) The verifier checks only images from Artifactory, against those keys, and never
      calls the public transparency log.
  (5) The constraint denies, checks pods, and exempts the same namespaces as Gatekeeper.
      KESTREL's copy of Ratify's template skips only the Istio add-on's two sidecars, by
      name and image repository, in every container list, and both the signature and
      registry constraints allow exactly those two. DA-2.2.2.
  (6) The signing template signs only by digest, keeps signatures off the public
      transparency log, verifies after signing, uses Azure Government, and names the
      same vault keys. Only the release runner's identity may use the release key.
  (7) Build provenance comes from the runner, is attached off the public transparency
      log, and is checked at the release gate by the provenance policy. The gate's public
      key matches the one admission trusts, and the policy's builders are exactly the
      team runners. AP-2.24.1 and AP-2.24.2.
  (8) Every admission rule has its template, denies, checks pods, and exempts only the
      system namespaces. Its exemptions are exactly the register's admission entries for
      it, each approved by the board, naming one image by digest, with an expiry date.
      The pipeline gate checks manifests and plans with the same rules, and the workflow
      tests them with the Gatekeeper release the clusters run. AP-2.19.1 to AP-2.19.3.

Run from the repository root: python infra/kubernetes/admission/check.py [admission-dir]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else HERE
INFRA = os.path.dirname(os.path.dirname(HERE))
errors = []

def load(name):
    return [d for d in yaml.safe_load_all(open(os.path.join(D, name), encoding='utf-8')) if d]

SYSTEM = {'kube-system', 'gatekeeper-system'}
P384 = 'MHYwEAYHKoZIzj0CAQYFK4EEACID'  # the DER prefix of every P-384 public key

# (1) Gatekeeper.
gk = load('gatekeeper-values.yaml')[0]
if gk.get('enableExternalData') is not True:
    errors.append('gatekeeper: external data must be on, so Ratify can answer')
if gk.get('validatingWebhookFailurePolicy') != 'Fail':
    errors.append('gatekeeper: the webhook must fail closed')
if set(gk.get('controllerManager', {}).get('exemptNamespaces', [])) != SYSTEM:
    errors.append(f'gatekeeper: only {sorted(SYSTEM)} may be exempt')

# (2) Ratify.
rt = load('ratify-values.yaml')[0]
if rt.get('cosign', {}).get('enabled') is not False or rt.get('notation', {}).get('enabled') is not False:
    errors.append("ratify: the chart's own verifiers must be off")
if rt.get('provider', {}).get('timeout', {}).get('validationTimeoutSeconds') != gk.get('validatingWebhookTimeoutSeconds'):
    errors.append("ratify: its timeout must match Gatekeeper's webhook timeout")
if 'v' + str(rt.get('gatekeeper', {}).get('version')) != gk.get('image', {}).get('release'):
    errors.append('ratify: its Gatekeeper version must match the Gatekeeper installed')

# (3) and (4) The trusted keys and the verifier.
vault_keys = {}
for spoke in ('plat-prod', 'plat-devtest'):
    t = open(os.path.join(INFRA, 'landing-zone', 'spokes', f'{spoke}.tfvars'), encoding='utf-8').read()
    for name, typ in re.findall(r'^\s*([a-z-]+-signing)\s*=\s*\{\s*type\s*=\s*"([A-Z-]+)"', t, re.M):
        vault_keys[name] = (spoke, typ)
WANT = {'trust-prod.yaml': ['release-signing'], 'trust-devtest.yaml': ['devtest-signing', 'release-signing']}
for f, want in WANT.items():
    docs = load(f)
    kmps = {d['metadata']['name']: d for d in docs if d['kind'] == 'KeyManagementProvider'}
    vers = [d for d in docs if d['kind'] == 'Verifier']
    if sorted(kmps) != sorted(want):
        errors.append(f'{f}: must trust exactly {want}, not {sorted(kmps)}')
    for name, k in kmps.items():
        p = k['spec'].get('parameters', {})
        body = ''.join(p.get('value', '').split()[3:-3]) if p.get('value') else ''
        if k['spec'].get('type') != 'inline' or p.get('contentType') != 'key' or 'PRIVATE' in p.get('value', '') \
                or not p.get('value', '').strip().startswith('-----BEGIN PUBLIC KEY-----') or not body.startswith(P384):
            errors.append(f'{f}: {name} must be an inline EC P-384 public key')
        if vault_keys.get(name, (None, None))[1] != 'EC-HSM':
            errors.append(f'{f}: {name} is not an HSM signing key in a platform vault')
    if len(vers) != 1 or vers[0]['spec'].get('name') != 'cosign':
        errors.append(f'{f}: needs exactly one Cosign verifier')
        continue
    for tp in vers[0]['spec']['parameters']['trustPolicies']:
        if tp.get('tLogVerify') is not False:
            errors.append(f'{f}: the verifier must not call the public transparency log')
        if tp.get('scopes') != ['artifactory.kestrel.mil/*']:
            errors.append(f'{f}: the verifier must cover only images from Artifactory')
        if sorted(k.get('provider') for k in tp.get('keys', [])) != sorted(want):
            errors.append(f'{f}: the verifier must check against {want}')

# (5) The constraint.
c = load('constraint.yaml')[0]
if c.get('kind') != 'RatifyVerification' or c['spec'].get('enforcementAction') != 'deny':
    errors.append('constraint: must deny what Ratify cannot verify')
if set(c['spec']['match'].get('excludedNamespaces', [])) != SYSTEM:
    errors.append('constraint: must exempt the same namespaces as Gatekeeper')
if not any('Pod' in k.get('kinds', []) for k in c['spec']['match'].get('kinds', [])):
    errors.append('constraint: must check pods')
SIDECARS = [{'name': 'istio-proxy', 'image_prefix': 'mcr.microsoft.com/oss/istio/proxyv2:'},
            {'name': 'istio-validation', 'image_prefix': 'mcr.microsoft.com/oss/istio/proxyv2:'}]
rt_tpl = load('ratify-verification-template.yaml')[0]
rego = rt_tpl['spec']['targets'][0]['rego']
if rt_tpl['spec']['crd']['spec']['names']['kind'] != 'RatifyVerification' or 'external_data({"provider": "ratify-provider"' not in rego:
    errors.append('ratify template: must define RatifyVerification and ask the Ratify provider')
for field in ('containers', 'initContainers', 'ephemeralContainers'):
    if f'c := input.review.object.spec.{field}[_]; not sidecar(c)]' not in rego:
        errors.append(f'ratify template: must send every {field} image to Ratify except the add-on sidecars')
if 'c.name == s.name' not in rego or 'startswith(c.image, s.image_prefix)' not in rego:
    errors.append('ratify template: a sidecar must match both its name and its image repository')
reg_c = yaml.safe_load(open(os.path.join(D, 'policies', 'constraints', 'allowed-registry.yaml'), encoding='utf-8'))
for where, params in (('constraint', c['spec'].get('parameters', {})), ('allowed-registry', reg_c['spec'].get('parameters', {}))):
    if params.get('sidecars') != SIDECARS:
        errors.append(f'{where}: may allow only the Istio add-on sidecars, {SIDECARS}')

# (6) The signing template and who may sign for release.
tpl = open(os.path.join(INFRA, 'pipeline', 'templates', 'image-signing.gitlab-ci.yml'), encoding='utf-8').read()
for need, why in [('--tlog-upload=false', 'keep signatures off the public transparency log'),
                  ('cosign verify', 'verify each signature after signing'),
                  ('AZURE_ENVIRONMENT: AZUREUSGOVERNMENT', 'use Azure Government'),
                  ('@sha256:*)', 'sign only by digest')]:
    if need not in tpl:
        errors.append(f'signing template: must {why}')
for name, (spoke, _) in vault_keys.items():
    if f'azurekms://kv-kestrel-{spoke}.vault.usgovcloudapi.net/{name}' not in tpl:
        errors.append(f'signing template: must name {name} in kv-kestrel-{spoke}')
wl = yaml.safe_load(open(os.path.join(INFRA, 'identity', 'workloads.yaml'), encoding='utf-8'))['identities']
holders = sorted(i['name'] for i in wl for g in i.get('vault_grants', []) if g['name'] == 'release-signing')
if holders != ['runner-release']:
    errors.append(f'only the release runner may use the release key, not {holders}')

# (7) Provenance.
prov = open(os.path.join(INFRA, 'pipeline', 'templates', 'provenance.gitlab-ci.yml'), encoding='utf-8').read()
for need, why in [('RUNNER_GENERATE_ARTIFACTS_METADATA: "true"', 'have the runner generate provenance'),
                  ('--tlog-upload=false', 'keep attestations off the public transparency log'),
                  ('--type slsaprovenance1', 'attach SLSA v1 provenance'),
                  ('--namespace provenance', 'check provenance with the provenance policy'),
                  ('--key infra/crypto/signing/devtest-signing.pub', 'verify against the dev/test public key')]:
    if need not in prov:
        errors.append(f'provenance template: must {why}')
for name in ('release-signing', 'devtest-signing'):
    pub = open(os.path.join(INFRA, 'crypto', 'signing', f'{name}.pub'), encoding='utf-8').read().split()
    for f in WANT:
        for d in load(f):
            if d['kind'] == 'KeyManagementProvider' and d['metadata']['name'] == name and d['spec']['parameters']['value'].split() != pub:
                errors.append(f'{f}: {name} does not match infra/crypto/signing/{name}.pub')
builders = json.load(open(os.path.join(INFRA, 'policy', 'provenance', 'builders.json'), encoding='utf-8'))['builders']['runners']
runners = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'runners.yaml'), encoding='utf-8'))['runners']
team = sorted(r['id'] for r in runners if not r.get('protected'))
if sorted(builders) != team or len(set(builders.values())) != len(builders):
    errors.append(f'provenance policy: its builders must be exactly the team runners {team}, each with its own ID')

# (8) The admission rules and their exemptions.
POL = os.path.join(D, 'policies')
templates = {}
for f in sorted(os.listdir(os.path.join(POL, 'templates'))):
    t = yaml.safe_load(open(os.path.join(POL, 'templates', f), encoding='utf-8'))
    templates[t['spec']['crd']['spec']['names']['kind']] = f
reg = yaml.safe_load(open(os.path.join(INFRA, 'policy', 'exemptions.yaml'), encoding='utf-8')).get('admission') or []
ROOT = os.path.dirname(INFRA)
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
approved = set(re.findall(r'^\| (CCB-\d{4}-\d{3}) \|[^\n]*\| Approved \|', log, re.M))
for e in reg:
    if e.get('decision') not in approved or not re.fullmatch(r'\S+@sha256:[0-9a-f]{64}', str(e.get('image', ''))) \
            or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(e.get('expires', ''))):
        errors.append(f"exemption {e}: needs an approved decision, one image by digest, and an expiry date")
constraints = sorted(os.listdir(os.path.join(POL, 'constraints')))
kinds = set()
for f in constraints:
    c = yaml.safe_load(open(os.path.join(POL, 'constraints', f), encoding='utf-8'))
    kinds.add(c['kind'])
    name = c['metadata']['name']
    if c['kind'] not in templates:
        errors.append(f'{f}: no template defines {c["kind"]}')
    if c['spec'].get('enforcementAction') != 'deny' or set(c['spec']['match'].get('excludedNamespaces', [])) != SYSTEM \
            or not any('Pod' in k.get('kinds', []) for k in c['spec']['match'].get('kinds', [])):
        errors.append(f'{f}: must deny, check pods, and exempt only {sorted(SYSTEM)}')
    want = sorted(((e['image'], e['decision'], str(e['expires'])) for e in reg if e.get('constraint') == name))
    have = sorted(((e['image'], e['decision'], str(e['expires'])) for e in c['spec'].get('parameters', {}).get('exemptions', [])))
    if want != have:
        errors.append(f'{f}: its exemptions do not match the register\'s admission entries for {name}')
for kind in sorted(set(templates) - kinds):
    errors.append(f'{templates[kind]}: defines {kind}, but no constraint uses it')
gate = open(os.path.join(INFRA, 'pipeline', 'templates', 'policy-gate.gitlab-ci.yml'), encoding='utf-8').read()
for need in ('conftest test plan.json --policy infra/policy/opa', 'infra/kubernetes/admission/policies/templates',
             'infra/kubernetes/admission/policies/constraints'):
    if need not in gate:
        errors.append(f'policy gate: must run {need}')
wf = open(os.path.join(ROOT, '.github', 'workflows', 'validate.yml'), encoding='utf-8').read()
if f"openpolicyagent/gator:{gk['image']['release']}" not in wf:
    errors.append(f"workflow: must test the admission rules with Gator {gk['image']['release']}, the release the clusters run")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Gatekeeper fails closed with Ratify, prod trusts only the release key, {len(vault_keys)} HSM signing keys '
      'match the trust files and the signing template, only the release runner signs releases, after a provenance check, '
      f'and {len(constraints)} admission rules deny with {len(reg)} exemptions')
