"""Check how KESTREL's services authenticate. ID-3.4.1 to ID-3.4.3, under AMP Section 2.

The rules:
  (1) Every class names a server certificate from a profile or authority that exists, a
      client authentication of mtls, workload-identity, or user, and a trust entry that
      exists. Two KESTREL workloads talk only by mutual TLS: every class whose clients are
      KESTREL workloads is mtls or workload-identity.
  (2) Internal trust is the program root alone. Every anchor names an authority or
      external anchor that exists.
  (3) Every enforcement file holds its text.
  (4) Every workload namespace manifest requires STRICT mutual TLS, and no Istio policy
      anywhere relaxes it to PERMISSIVE or DISABLE, or turns mesh TLS off for a host.
  (5) Every API in the inventory authenticates callers by a method this file's classes
      allow, or is unknown with a task to find it.
  (6) Every exception names what it replaces, its reason, what stands in, its review,
      and an enforcement file that holds its text.
  (7) AMP Section 2 links this file.

The rules live in workloads.yaml's service_authentication section, beside the workload
identities they rely on.

Run from the repository root: python infra/identity/check_service_authentication.py [workloads.yaml]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'workloads.yaml'), encoding='utf-8'))['service_authentication']
# The test points SERVICE_AUTH_K8S at an edited copy of the Kubernetes tree.
K8S = os.environ.get('SERVICE_AUTH_K8S') or os.path.join(ROOT, 'infra', 'kubernetes')
pki = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'crypto', 'pki', 'certificate-profiles.yaml'), encoding='utf-8'))
apis = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'apis.yaml'), encoding='utf-8'))
amp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md'), encoding='utf-8').read()
errors = []

known = {a['id'] for a in pki.get('authorities') or []} | {a['id'] for a in pki.get('external_anchors') or []} \
    | {p['id'] for p in pki.get('profiles') or []}
trust = reg.get('trust') or {}


def holds(e):
    path = os.path.join(ROOT, str(e.get('file')))
    return os.path.isfile(path) and str(e.get('text')) in open(path, encoding='utf-8').read()


# (1) and (3) Classes.
for c in reg.get('classes') or []:
    n = c.get('id')
    if c.get('server') not in known | {'provider'}:
        errors.append(f"{n}: presents {c.get('server')!r}, which is no certificate profile or authority")
    if c.get('client_auth') not in ('mtls', 'workload-identity', 'user'):
        errors.append(f'{n}: client authentication must be mtls, workload-identity, or user')
    if c.get('trust') not in set(trust) | {'provider'}:
        errors.append(f"{n}: names trust {c.get('trust')!r}, which this file does not define")
    if c.get('client_auth') == 'user' and c.get('server') != trust.get('edge_server'):
        errors.append(f'{n}: a user-facing service presents the edge authority, {trust.get("edge_server")}')
    if c.get('client_auth') == 'mtls' and c.get('trust') != 'internal':
        errors.append(f'{n}: mutual TLS between KESTREL workloads trusts only the internal anchors')
    if not c.get('enforced_by'):
        errors.append(f'{n}: names nothing that enforces it')
    for e in c.get('enforced_by') or []:
        if not holds(e):
            errors.append(f"{n}: {e.get('file')} does not hold {e.get('text')!r}")

# (2) Trust.
if (trust.get('internal') or {}).get('anchors') != ['kestrel-root-ca']:
    errors.append('internal services trust the program root alone')
for k, t in trust.items():
    for a in (t.get('anchors') if isinstance(t, dict) else [t]) or []:
        if a not in known:
            errors.append(f'trust {k}: anchor {a} is no authority or external anchor')

# (4) The mesh.
strict = re.compile(r'kind:\s*PeerAuthentication.*?mtls:\s*\n\s*mode:\s*STRICT', re.S)
for path in glob.glob(os.path.join(K8S, 'namespaces', '**', '*.yaml'), recursive=True):
    text = open(path, encoding='utf-8').read()
    if re.search(r'^kind:\s*Namespace\s*$', text, re.M) and not strict.search(text):
        errors.append(f'{os.path.relpath(path, K8S)}: a workload namespace must require STRICT mutual TLS')
for path in glob.glob(os.path.join(K8S, '**', '*.yaml'), recursive=True):
    if os.sep + 'tests' + os.sep in path:
        continue
    text = open(path, encoding='utf-8').read()
    if re.search(r'^\s*mode:\s*(PERMISSIVE|DISABLE)\s*$', text, re.M):
        errors.append(f'{os.path.relpath(path, K8S)}: relaxes mesh mutual TLS')
    for doc in text.split('\n---'):
        if re.search(r'kind:\s*DestinationRule', doc) and re.search(r'mode:\s*(DISABLE|SIMPLE)\b', doc):
            errors.append(f'{os.path.relpath(path, K8S)}: a destination rule turns mesh mutual TLS off')

# (5) The API inventory.
allowed = {'mtls': {'mesh-mtls'}, 'user': {'entra-token', 'partner-certificate', 'product-sso'},
           'workload-identity': {'entra-token'}}
methods = set().union(*(allowed.get(c.get('client_auth'), set()) for c in reg.get('classes') or []))
for a in apis.get('apis') or []:
    m = a.get('authentication')
    if m == 'unknown' and a.get('task'):
        continue
    if m not in methods:
        errors.append(f"{a.get('id')}: authenticates by {m!r}, which no service class allows")

# (6) Exceptions.
for e in reg.get('without_mtls') or []:
    if not all(e.get(k) for k in ('instead_of', 'reason', 'compensating', 'review')):
        errors.append(f"{e.get('connection')}: an exception names what it replaces, its reason, what stands in, and its review")
    if not holds(e.get('enforced_by') or {}):
        errors.append(f"{e.get('connection')}: its enforcement file does not hold what it says")

# (7) The AMP.
sec2 = amp.split('## 2. Authentication Policy', 1)[-1].split('\n## ', 1)[0]
if 'infra/identity/workloads.yaml' not in sec2 or '`service_authentication`' not in sec2:
    errors.append('AMP Section 2 must link the service authentication rules')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['classes'])} service classes authenticate by certificate or workload identity, "
      f"internal services trust the program root alone, and {len(reg.get('without_mtls') or [])} exceptions are recorded")
