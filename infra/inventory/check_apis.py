"""Check the runtime API inventory against intake, the gateway, and the program's taxonomies. AP-5.7.1 and AP-5.7.2.

The rules, from ASP Section 5:
  (1) Every application whose intake answer exposes an API has an entry, a GraphQL answer
      has a GraphQL entry, and every entry's application is an inventory record, a
      deployed application, or an API the gateway publishes.
  (2) An entry's schema is the one its intake record names. A schema kept in this
      repository declares exactly the entry's routes.
  (3) Every API the gateway publishes has its entry, with the same application, owner,
      and schema.
  (4) The owner is an owner-team value, and matches the application's record. The
      information types are CCSD rows from the label set. The authentication method is
      one the inventory lists. An unknown method names its task, and a confirmed absence
      names its finding. Authorization is stated.
  (5) Each entry names where it is observed, or why it cannot be, and declares at least
      one well-formed route. IDs are unique.
  (6) ASP Section 5 names this inventory and the discovery job.

Run from the repository root: python infra/inventory/check_apis.py [apis.yaml] [asp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'apis.yaml'), encoding='utf-8'))
asp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read()
apps = load('infra', 'inventory', 'applications.yaml')['applications']
tagging = load('infra', 'inventory', 'tagging.yaml')
owners = next(v['allowed'] for k, v in tagging['tags'].items() if k == 'owner-team') if 'tags' in tagging else []
rows = set(load('infra', 'catalog', 'labels.yaml')['rows'])
gateway = load('infra', 'network', 'api-protection.yaml')
aliases = load('infra', 'inventory', 'deployments.yaml').get('aliases', {})
labels = set()
for f in glob.glob(os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces', '*', '*.yaml')):
    labels |= set(re.findall(r'kestrel\.mil/app:\s*([\w-]+)', open(f, encoding='utf-8').read()))
API_ANSWERS = {'Public or B2B API', 'Internal or service-to-service API', 'GraphQL', 'WebSockets', 'Webhook receiver'}
ROUTE = re.compile(r'^(?:(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|ANY) /[\w./{}*-]*|/[\w.]+\.[\w]+/\w+)$')
OBSERVERS = {'appgw', 'apim', 'mesh'}
errors = []
entries = reg.get('apis') or []
methods = reg.get('authentication_methods') or {}
published = {a['application'] for a in gateway['apis'].values()}

# (5) IDs and routes first, since later rules read them.
ids = [e.get('id') for e in entries]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: the ID is used twice')
by_app = {}
for e in entries:
    by_app.setdefault(e.get('application'), []).append(e)
    if not e.get('routes'):
        errors.append(f"{e.get('id')}: declares no route")
    for r in e.get('routes') or []:
        if not ROUTE.match(r):
            errors.append(f"{e.get('id')}: route {r!r} is not METHOD /path or /package.Service/Method")
    obs = set(e.get('observed_by') or [])
    if not obs <= OBSERVERS:
        errors.append(f"{e.get('id')}: observed_by names {sorted(obs - OBSERVERS)}, not the edge, the gateway, or the mesh")
    if not obs and not e.get('unobserved_reason'):
        errors.append(f"{e.get('id')}: is observed nowhere, and says not why")
    if not e.get('hosts'):
        errors.append(f"{e.get('id')}: names no host it answers on")

# (1) and (2) Intake.
for key, a in apps.items():
    rec = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'jira', 'records', a['intake']), encoding='utf-8'))
    answer = {x.strip() for x in str(rec['answers'].get('Interfaces exposed', '')).replace('[ANSWER REQUIRED]', '').split(',')}
    mine = by_app.get(key, [])
    if answer & API_ANSWERS and not mine:
        errors.append(f'{key}: intake shows an API, and the inventory has no entry for it')
    if 'GraphQL' in answer and not any(e.get('kind') == 'graphql' for e in mine):
        errors.append(f'{key}: intake shows a GraphQL API, and the inventory has no GraphQL entry')
    schemas = str(rec['fields'].get('api_schemas', '')).lower()
    for e in mine:
        if str(e.get('schema', '')).split(',')[0].lower() not in schemas:
            errors.append(f"{e['id']}: schema is not the one intake recorded for {key}")
        if e.get('owner') != a.get('owner'):
            errors.append(f"{e['id']}: owner {e.get('owner')} is not {key}'s owner, {a.get('owner')}")
deployed = set(apps) | labels | set(aliases.values()) | published
for e in entries:
    if e.get('application') not in deployed:
        errors.append(f"{e.get('id')}: application {e.get('application')} is not a record, a deployed application, or a published API")
    path = os.path.join(ROOT, str(e.get('schema', '')))
    if os.path.isfile(path):
        spec = yaml.safe_load(open(path, encoding='utf-8'))
        base = next((g['path'] for g in gateway['apis'].values() if g['schema'] in str(e['schema'])), '').strip('/')
        want = sorted(f"{m.upper()} /{base}{p}" if base else f'{m.upper()} {p}' for p, ops in spec.get('paths', {}).items() for m in ops
                      if m in ('get', 'post', 'put', 'patch', 'delete'))
        if sorted(e.get('routes') or []) != want:
            errors.append(f"{e['id']}: routes {sorted(e.get('routes') or [])} differ from its schema's {want}")

# (3) The gateway.
for gid, g in gateway['apis'].items():
    match = [e for e in entries if e.get('id') == gid]
    if not match:
        errors.append(f'gateway API {gid}: has no inventory entry')
        continue
    e = match[0]
    if e.get('application') != g['application'] or e.get('owner') != g['owner'] or g['schema'] not in str(e.get('schema')):
        errors.append(f'gateway API {gid}: the inventory records a different application, owner, or schema')

# (4) Enrichment.
for e in entries:
    if e.get('owner') not in owners:
        errors.append(f"{e.get('id')}: owner {e.get('owner')} is not an owner-team value")
    if not e.get('info_types') or not set(e['info_types']) <= rows:
        errors.append(f"{e.get('id')}: information types {e.get('info_types')} are not CCSD rows")
    auth = e.get('authentication')
    if auth not in methods:
        errors.append(f'{e.get("id")}: authentication {auth} is not one of {sorted(methods)}')
    if auth == 'unknown' and not e.get('task'):
        errors.append(f"{e.get('id')}: an unknown authentication method names the task that will confirm it")
    if auth == 'none' and not e.get('finding'):
        errors.append(f"{e.get('id')}: a confirmed absence of authentication is a finding, and names it")
    if not e.get('authorization'):
        errors.append(f"{e.get('id')}: states no authorization")

# (6) The ASP.
for what, needle in {'the inventory': 'infra/inventory/apis.yaml', 'the discovery job': 'infra/inventory/api_discovery.py'}.items():
    if needle not in asp:
        errors.append(f'ASP: does not name {what}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(entries)} APIs across {len(by_app)} applications, each with its intake schema, owner, information types, and "
      f"authentication, {sum(1 for e in entries if e.get('observed_by'))} of them observed at the edge, gateway, or mesh")
