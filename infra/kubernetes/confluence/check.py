"""Check Confluence's Helm values and storage against the roots and registers they rely on.

AP-1.4. The threat model describes Confluence from these files, so they must agree with
what the database and file share roots build, what the vault holds, and the token limits
the design names.

  (1) images come through Artifactory's mirror, pinned by digest, and Confluence is 10.1
      or later, which OAuth 2.0 application links need
  (2) the database URL names the Confluence server the databases root builds, and verifies
      its certificate
  (3) the shared home binds the NFS share the file shares root builds, with encryption in
      transit
  (4) secrets come from the vault under Confluence's own grants, through its identity
  (5) personal access tokens expire within 90 days, and none may be non-expiring
  (6) Confluence listens on the port the namespace baseline admits, sends no analytics,
      and runs without Synchrony
  (7) the edge serves Confluence at the host its proxy settings name, and the gateway
      route sends that edge's backend host to Confluence's own service and nowhere else

Run from the repository root: python infra/kubernetes/confluence/check.py [repository-root]
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
CF = os.path.join(ROOT, 'infra', 'kubernetes', 'confluence')
LZ = os.path.join(ROOT, 'infra', 'landing-zone')
values = yaml.safe_load(open(os.path.join(CF, 'values.yaml'), encoding='utf-8'))
docs = {d['kind']: d for d in yaml.safe_load_all(open(os.path.join(CF, 'storage.yaml'), encoding='utf-8')) if d}
workloads = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml'), encoding='utf-8'))
dbvars = open(os.path.join(LZ, 'databases', 'kestrel.auto.tfvars'), encoding='utf-8').read()
fsvars = open(os.path.join(LZ, 'file-shares', 'kestrel.auto.tfvars'), encoding='utf-8').read()
plat = open(os.path.join(LZ, 'spokes', 'plat-prod.tfvars'), encoding='utf-8').read()
route = {d['kind']: d for d in yaml.safe_load_all(open(os.path.join(ROOT, 'infra', 'kubernetes', 'certificates', 'confluence.yaml'), encoding='utf-8')) if d}
edge = open(os.path.join(LZ, 'edge', 'kestrel.auto.tfvars'), encoding='utf-8').read()
errors = []
MIRROR = 'artifactory.kestrel.mil/dockerhub/'
DIGEST = re.compile('@sha256:[0-9a-f]{64}$')

# (1) Images.
image = values['image']['repository'] + ':' + str(values['image']['tag'])
if not image.startswith(MIRROR) or not DIGEST.search(image):
    errors.append('Confluence' + chr(39) + 's image must come through Artifactory' + chr(39) + 's mirror, pinned by digest')
m = re.match(r'(\d+)\.(\d+)', str(values['image']['tag']))
if not m or (int(m.group(1)), int(m.group(2))) < (10, 1):
    errors.append('Confluence must be 10.1 or later, which OAuth 2.0 application links need')
for c in values.get('additionalContainers') or []:
    if not c['image'].startswith(MIRROR) or not DIGEST.search(c['image']):
        errors.append(f'{c["name"]}: its image must come through Artifactory' + chr(39) + 's mirror, pinned by digest')

# (2) Database.
url = values['database']['url']
db = re.search(r'^  confluence = [{](.*?)^  [}]', dbvars, re.M | re.S)
name = re.search(r'database += "([^"]+)"', db.group(1)).group(1) if db else None
if not db or f'//psql-kestrel-confluence.postgres.database.usgovcloudapi.net:5432/{name}?' not in url:
    errors.append('the database URL must name the Confluence server and database the databases root builds')
if 'sslmode=verify-full' not in url:
    errors.append('the database connection must verify the server' + chr(39) + 's certificate')

# (3) Shared home.
share = re.search(r'^  confluence = [{](.*?)^  [}]', fsvars, re.M | re.S)
account = re.search(r'account_name += "([^"]+)"', share.group(1)).group(1) if share else None
share_name = re.search(r'share_name += "([^"]+)"', share.group(1)).group(1) if share else None
claim = (values['volumes']['sharedHome'].get('customVolume') or {}).get('persistentVolumeClaim', {}).get('claimName')
pv, pvc = docs.get('PersistentVolume'), docs.get('PersistentVolumeClaim')
attrs = (pv or {}).get('spec', {}).get('csi', {}).get('volumeAttributes', {})
if not pvc or claim != pvc['metadata']['name'] or pvc['spec'].get('volumeName') != (pv or {}).get('metadata', {}).get('name'):
    errors.append('the shared home must be a claim bound to its own persistent volume')
if attrs.get('storageAccount') != account or attrs.get('shareName') != share_name or attrs.get('protocol') != 'nfs':
    errors.append('the shared home must bind the NFS share the file shares root builds')
if str(attrs.get('encryptInTransit')).lower() != 'true':
    errors.append('the shared home must be mounted with encryption in transit')

# (4) Secrets and identity.
ident = next((w for w in workloads['identities'] if w['name'] == 'confluence'), None)
spc = docs.get('SecretProviderClass')
objects = re.findall(r'objectName: (\S+)', (spc or {}).get('spec', {}).get('parameters', {}).get('objects', ''))
granted = sorted(g['name'] for g in (ident or {}).get('vault_grants', []))
held = set(re.findall(r'^  ([a-z0-9-]+) += "', plat.split('held_secrets = {', 1)[1].split(NL := chr(10) + '}', 1)[0], re.M))
if not ident or ident.get('namespace') != 'confluence' or ident.get('service_account') != values['serviceAccount']['name']:
    errors.append('Confluence' + chr(39) + 's service account must be the one its workload identity federates')
if sorted(objects) != granted:
    errors.append(f'the secret provider reads {sorted(objects)}, but Confluence is granted {granted}')
for o in objects:
    if o not in held:
        errors.append(f'{o}: Platform Prod' + chr(39) + 's vault holds no such secret')
client = values['serviceAccount']['annotations'].get('azure.workload.identity/client-id')
if not spc or spc['spec']['parameters'].get('clientID') != client:
    errors.append('the secret provider must use Confluence' + chr(39) + 's own identity')

# (5) Personal access tokens.
props = dict(a[2:].split('=', 1) for a in values['confluence'].get('additionalJvmArgs', []) if a.startswith('-D') and '=' in a)
if props.get('atlassian.pats.eternal.tokens.enabled') != 'false':
    errors.append('no personal access token may be non-expiring')
days = props.get('atlassian.pats.max.tokens.expiry.days')
if not (days or '').isdigit() or int(days) > 90:
    errors.append('personal access tokens must expire within 90 days')

# (6) Port, analytics, and Synchrony.
if values['confluence'].get('ports', {}).get('http') != 8080:
    errors.append('Confluence must listen on 8080, the only port the namespace baseline admits')
if values.get('atlassianAnalyticsAndSupport', {}).get('analytics', {}).get('enabled') is not False:
    errors.append('Atlassian analytics must stay off')
if values.get('synchrony', {}).get('enabled') is not False:
    errors.append('Synchrony must stay off, since no flow maps it')

# (7) Edge and gateway route. The chart names its service after the release, confluence,
# on its service port.
listener = re.search(r'^  confluence += [{] host = "([^"]+)", backend = "([^"]+)"', edge, re.M)
host, backend = (listener.group(1), listener.group(2)) if listener else (None, None)
ingress = values.get('ingress') or {}
if not listener or ingress.get('host') != host or ingress.get('https') is not True or ingress.get('create') is not False:
    errors.append('Confluence' + chr(39) + 's proxy host must be the host the edge serves it at, over HTTPS, with no Ingress of its own')
gateway, vs = route.get('Gateway'), route.get('VirtualService')
gateway_hosts = [h for s in (gateway or {}).get('spec', {}).get('servers', []) for h in s.get('hosts', [])]
destinations = [d['destination'] for r in (vs or {}).get('spec', {}).get('http', []) for d in r.get('route', [])]
service = f'{values.get("fullnameOverride") or "confluence"}.confluence.svc.cluster.local'
port = (values['confluence'].get('service') or {}).get('port', 80)
if gateway_hosts != [backend] or (vs or {}).get('spec', {}).get('hosts') != [backend]:
    errors.append('the gateway and its route must serve exactly the backend host the edge sends Confluence to')
if not destinations or any(d.get('host') != service or d.get('port', {}).get('number') != port for d in destinations):
    errors.append(f'the route must send every request to {service} on port {port} and nowhere else')

if errors:
    sys.exit(chr(10).join(errors))
print(f'Confluence {m.group(0)} from the mirror at {host}, on psql-kestrel-confluence and {account}, with {len(objects)} vault secrets and tokens limited to {days} days')
