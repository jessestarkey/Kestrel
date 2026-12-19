"""Check the external runtime service inventory and the client code controls. AP-2.9.1 and AP-2.9.2.

The rules, from ASP Section 3:
  (1) Every service names what it is, a provider the provider register holds as current,
      an owning team, its status, and its retention and incident-notification terms.
  (2) Its residency stays within the SA-9(5) parameter for its provider.
  (3) Every consumer resolves to an inventory record or a deployed application, and
      states its purpose, the data classes it sends, from intake's data options, and the
      credential it uses.
  (4) A service in use leaves through a private endpoint the network register holds. A
      planned one names its phase and what its egress waits for. Every private endpoint
      is a service's egress or a platform endpoint with its reason, and never both.
  (5) Every application whose intake shows a vendor-hosted component or a third-party
      model API calls a registered service.
  (6) The edge's content security policy names no origin but the application's own, it
      covers at least one first-party web application, and the client code and release
      gates exist.
  (7) ASP Section 3 names the inventory and both gates.

Run from the repository root: python infra/inventory/check_external_services.py [external-services.yaml] [asp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'external-services.yaml'), encoding='utf-8'))
asp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
providers = load('tools', 'inherited', 'providers.yaml')['providers']
apps = load('infra', 'inventory', 'applications.yaml')['applications']
aliases = load('infra', 'inventory', 'deployments.yaml').get('aliases', {})
pes = {e['service'] for e in load('infra', 'network', 'private-endpoints.yaml')['endpoints']}
intake = load('infra', 'jira', 'intake.yaml')
DATA = {o for q in intake['questions'] if q['item'] == 'KESTREL data and contractual scope' for o in q['options']} - {'None'}
labels = set()
for f in glob.glob(os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces', '*', '*.yaml')):
    labels |= set(re.findall(r'kestrel\.mil/app:\s*([\w-]+)', open(f, encoding='utf-8').read()))
deployed = set(apps) | labels | set(aliases.values())
errors = []

consumers_all, egress = set(), set()
for sid, s in (reg.get('services') or {}).items():
    # (1)
    for k in ('service', 'owner', 'retention', 'incident_notification'):
        if not s.get(k):
            errors.append(f'{sid}: has no {k}')
    p = providers.get(s.get('provider'))
    if not p or p.get('status') != 'current':
        errors.append(f"{sid}: provider {s.get('provider')} is not current in the provider register")
    if s.get('status') not in ('in use', 'planned'):
        errors.append(f"{sid}: status is in use or planned, not {s.get('status')}")
    # (2)
    allowed = (reg.get('residency') or {}).get(s.get('provider'), [])
    if not s.get('residency') or not set(s['residency']) <= set(allowed):
        errors.append(f"{sid}: residency {s.get('residency')} is outside the SA-9(5) parameter {allowed}")
    # (3)
    if not s.get('consumers'):
        errors.append(f'{sid}: names no application that calls it')
    for app, c in (s.get('consumers') or {}).items():
        consumers_all.add(aliases.get(app, app))
        if app not in deployed:
            errors.append(f'{sid}: consumer {app} is neither an inventory record nor a deployed application')
        if not (c.get('purpose') and c.get('credential')):
            errors.append(f'{sid}: {app} needs the purpose of its calls and the credential it uses')
        if not c.get('data') or not set(c['data']) <= DATA:
            errors.append(f"{sid}: {app}'s data classes {c.get('data')} are not intake's options {sorted(DATA)}")
    # (4)
    e = s.get('egress') or {}
    if s.get('status') == 'in use':
        if e.get('private_endpoint') not in pes:
            errors.append(f"{sid}: in use, so it leaves through a private endpoint the network register holds, not {e}")
        egress.add(e.get('private_endpoint'))
    elif not (isinstance(s.get('phase'), int) and e.get('pending')):
        errors.append(f'{sid}: a planned service names its phase and what its egress waits for')
platform = reg.get('platform_endpoints') or {}
for pe in sorted(pes):
    if pe in egress and pe in platform:
        errors.append(f'private endpoint {pe}: is both a service egress and a platform endpoint')
    elif pe not in egress and not str(platform.get(pe, '')).strip():
        errors.append(f'private endpoint {pe}: is neither a registered service nor a platform endpoint with its reason')
for pe in platform:
    if pe not in pes:
        errors.append(f'platform endpoint {pe}: is not in the network register')

# (5)
for key, a in apps.items():
    rec = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'jira', 'records', a['intake']), encoding='utf-8'))['answers']
    hosted = str(rec.get('Vendor-hosted or SaaS components', '')).startswith('Yes')
    model = 'Third-party model APIs' in str(rec.get('APIs it calls', ''))
    if (hosted or model) and key not in consumers_all:
        errors.append(f'{key}: intake shows a vendor-hosted component or a model API, and it calls no registered service')

# (6)
edge = open(os.path.join(ROOT, 'infra', 'landing-zone', 'edge', 'main.tf'), encoding='utf-8').read()
m = re.search(r'content_security_policy = join\("; ", \[(.*?)\]\)', edge, re.S)
csp = m.group(1) if m else ''
if not csp or re.search(r'https?:|\*|unsafe-', csp) or "script-src 'self'" not in csp:
    errors.append("edge: the content security policy must load scripts from the application's own origin only")
tfvars = open(os.path.join(ROOT, 'infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
if not re.search(r'client_code = "first-party"', tfvars):
    errors.append('edge: no web application is marked first-party, so the policy covers none')
for f in ('infra/pipeline/templates/client-code.gitlab-ci.yml', 'infra/pipeline/scripts/client_code_gate.py',
          'infra/pipeline/scripts/external_services_gate.py'):
    if not os.path.exists(os.path.join(ROOT, f)):
        errors.append(f'{f} is missing')
reg_tpl = open(os.path.join(ROOT, 'infra', 'pipeline', 'templates', 'inventory-registration.gitlab-ci.yml'), encoding='utf-8').read()
if 'external_services_gate.py' not in reg_tpl:
    errors.append('the release registration does not run the external service gate')

# (7)
for what, needle in {'the inventory': 'infra/inventory/external-services.yaml', 'the client code gate': 'infra/pipeline/templates/client-code.gitlab-ci.yml',
                     'the release gate': 'infra/pipeline/scripts/external_services_gate.py'}.items():
    if needle not in asp:
        errors.append(f'ASP: does not name {what}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['services'])} external runtime services, every private endpoint accounted for, residency within SA-9(5), "
      f"and first-party web applications held to their own origin")
