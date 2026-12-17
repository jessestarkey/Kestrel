"""Check Dependency-Track's deployment against the rest of the repository. AP-5.12.1.

The rules:
  (1) Both images come through Artifactory's ghcr.io mirror, pinned by digest, from a
      path the mirror allows.
  (2) Dependency-Track reaches out only to the three vulnerability sources, the service
      desk, and GitLab. The Cilium policy allows exactly the three sources, and the rule
      base allows those three under F30, plus only the sources the VPMP tiering job in
      the same namespace reads, which infra/jira/check_due_dates.py checks.
  (3) Every project is analyzed again at least once a day, and telemetry is off.
  (4) The database is the databases root's server, reached over TLS that verifies its
      certificate, with pg_trgm allowed and PostgreSQL 14 or later. Its key is in the
      customer-managed key register.
  (5) Every secret the namespace reads is held by Platform Prod's vault and granted to
      Dependency-Track's identity, whose client ID the service account and the secret
      provider both name. No credential appears in the values.
  (6) GitHub is reached as a GitHub App whose key the vault holds, and every source the
      VPMP relies on is on.
  (7) The release pipeline signs in with the provider, audience, and service account the
      settings define, only on protected tags, and tags the project with its VPMP clock.
  (7a) Release candidates are enriched under a second account that may only upload,
      read findings, and record analyses, from protected tags, and their projects are
      tagged as candidates rather than fielded. AP-2.11.2 and AP-2.11.3.
  (8) New vulnerabilities open tickets through the KESTREL template, for fielded releases.

Run from the repository root: python infra/kubernetes/dependency-track/check.py [repository-root]
"""
import os, re, sys
import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
DT = ('infra', 'kubernetes', 'dependency-track')
values = yaml.safe_load(read(*DT, 'values.yaml'))
settings = yaml.safe_load(read(*DT, 'settings.yaml'))
ns_docs = [d for d in yaml.safe_load_all(read(*DT, 'namespace.yaml')) if d]
rulebase = yaml.safe_load(read('infra', 'network', 'rulebase.yaml'))
workloads = yaml.safe_load(read('infra', 'identity', 'workloads.yaml'))
cmk = yaml.safe_load(read('infra', 'crypto', 'keys', 'cmk-register.yaml'))
plat_prod = read('infra', 'landing-zone', 'spokes', 'plat-prod.tfvars')
db_vars = read('infra', 'landing-zone', 'databases', 'kestrel.auto.tfvars')
sbom = read('infra', 'pipeline', 'templates', 'sbom.gitlab-ci.yml')
errors = []

FEEDS = {'nvd.nist.gov', 'api.github.com', 'storage.googleapis.com'}
INTERNAL = {'servicedesk.plat-prod.az.kestrel.mil', 'gitlab.kestrel.mil'}
JOB = {u.split('/')[2] for u in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'vpmp', 'tiers.yaml'), encoding='utf-8'))['sources'].values()}
api = values.get('apiServer', {})
env = {e['name']: str(e.get('value', '')) for e in api.get('extraEnv', [])}

# (1) Images.
registry = values.get('image', {}).get('registry')
paths = []
for m in re.finditer(r'^    ghcr:\n(?:      .*\n)*?      paths: \[([^\]]*)\]', read('infra', 'artifactory', 'repositories.yaml'), re.M):
    paths = [p.strip() for p in m[1].split(',')]
if registry != 'artifactory.kestrel.mil/ghcr':
    errors.append(f'images must come through Artifactory\'s ghcr.io mirror, not {registry}')
for role, img in (('apiServer', api.get('image', {})), ('frontend', values.get('frontend', {}).get('image', {}))):
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', str(img.get('tag', ''))):
        errors.append(f'{role}: the image must be pinned by digest')
    if not any(str(img.get('repository', '')).startswith(p) for p in paths):
        errors.append(f'{role}: {img.get("repository")} is not a path the ghcr.io mirror allows')

# (2) Outbound reach.
allowed = set(env.get('DT_OUTBOUND_ALLOWED_DESTINATIONS', '').split(','))
if allowed != FEEDS | INTERNAL:
    errors.append(f'the outbound allow-list must be exactly the three sources, the service desk, and GitLab, not {sorted(allowed)}')
cilium = [d for d in ns_docs if d['kind'] == 'CiliumNetworkPolicy']
fqdns = {f['matchName'] for d in cilium for e in d['spec'].get('egress', []) for f in e.get('toFQDNs', [])}
if fqdns != FEEDS:
    errors.append(f'the namespace may reach by name exactly the three sources, not {sorted(fqdns)}')
category = rulebase.get('url_categories', {}).get('kestrel-advisory-feeds', {})
if set(category.get('urls', [])) != FEEDS | JOB or category.get('flows') != ['F30']:
    errors.append("the rule base must allow exactly the three sources and the tiering job's under F30")
rule = next((r for r in rulebase.get('rules', []) if r.get('url_category') == 'kestrel-advisory-feeds'), None)
if not rule or rule.get('source') != ['plat-prod-runners'] or rule.get('action') != 'allow':
    errors.append('one rule must allow the three sources from Platform Prod\'s cluster subnet')

# (3) Daily analysis and telemetry.
if not env.get('DT_TASK_PORTFOLIO_ANALYSIS_MAX_ANALYSIS_AGE_MS', '').isdigit() or int(env['DT_TASK_PORTFOLIO_ANALYSIS_MAX_ANALYSIS_AGE_MS']) > 86400000:
    errors.append('every project must be analyzed again at least once a day')
if env.get('DT_TELEMETRY_SUBMISSION_DEFAULT_ENABLED') != 'false':
    errors.append('telemetry submission must be off')

# (4) The database.
jdbc = values.get('database', {}).get('jdbcUrl', '')
host = re.match(r'jdbc:postgresql://(psql-kestrel-([a-z0-9-]+))\.postgres\.database\.usgovcloudapi\.net:5432/(\w+)\?(.*)', jdbc)
servers = re.search(r'^servers = \{(.*?)^\}', db_vars, re.M | re.S)
if not host:
    errors.append('the database must be a KESTREL flexible server on its private name')
elif not servers or not re.search(rf'^  {host[2]} = \{{', servers[1], re.M):
    errors.append(f'{host[1]} is not a server the databases root builds')
else:
    block = re.search(rf'^  {host[2]} = \{{(.*?)^  \}}', servers[1], re.M | re.S)[1]
    params = dict(p.split('=', 1) for p in host[4].split('&'))
    if params.get('sslmode') != 'verify-full' or not params.get('sslrootcert'):
        errors.append('the database connection must verify the server\'s certificate')
    if f'database   = "{host[3]}"' not in block:
        errors.append(f'the databases root does not create database {host[3]}')
    if '"PG_TRGM"' not in block:
        errors.append('the server must allow pg_trgm, which Dependency-Track needs')
    v = re.search(r'version\s*=\s*"(\d+)"', block)
    if not v or int(v[1]) < 14:
        errors.append('Dependency-Track needs PostgreSQL 14 or later')
    key = re.search(r'key_name\s*=\s*"([^"]+)"', block)
    if not key or not any(k['spoke'] == 'plat-prod' and k['name'] == key[1] for k in cmk['keys']):
        errors.append('the server\'s key is not in the customer-managed key register')

# (5) Secrets and identity.
identity = next((w for w in workloads['identities'] if w['name'] == 'dependency-track'), None)
spc = next((d for d in ns_docs if d['kind'] == 'SecretProviderClass'), None)
sa = values.get('serviceAccount', {})
if not identity or identity.get('namespace') != 'dependency-track' or identity.get('service_account') != sa.get('name'):
    errors.append('Dependency-Track needs a workload identity for its namespace and service account')
elif not spc:
    errors.append('the namespace needs a secret provider class')
else:
    granted = {g['name'] for g in identity.get('vault_grants', []) if g['spoke'] == 'plat-prod' and g['kind'] == 'secret'}
    objects = set(re.findall(r'objectName: (\S+)', spc['spec']['parameters']['objects']))
    for o in sorted(objects):
        if o not in granted:
            errors.append(f'{o}: the namespace reads it, but Dependency-Track\'s identity holds no grant on it')
        if not re.search(rf'^  {re.escape(o)}\s*=', plat_prod, re.M):
            errors.append(f'{o}: Platform Prod\'s vault holds no such secret')
    for g in sorted(granted - objects):
        errors.append(f'{g}: granted to Dependency-Track but never read')
    client = sa.get('annotations', {}).get('azure.workload.identity/client-id')
    if spc['spec']['parameters'].get('clientID') != client:
        errors.append('the secret provider and the service account must name the same identity')
    if api.get('podLabels', {}).get('azure.workload.identity/use') != 'true':
        errors.append('the API server must use workload identity')
    synced = {s['secretName'] for s in spc['spec'].get('secretObjects', [])}
    wanted = {values['database']['existingSecret']['name'], values['secretManagement']['database']['kek']['existingSecret']['name']}
    if not wanted <= synced:
        errors.append(f'the secret provider must sync {sorted(wanted - synced)}')
db, kek = values.get('database', {}), values.get('secretManagement', {}).get('database', {}).get('kek', {})
if db.get('password') or db.get('username') or kek.get('value'):
    errors.append('a credential appears in the values, which must name vault-synced secrets instead')

# (6) Vulnerability sources.
src = settings.get('vulnerability_sources', {})
for s in ('nvd', 'github', 'osv'):
    if not src.get(s, {}).get('enabled'):
        errors.append(f'{s} must be on, since the VPMP relies on it')
gh = src.get('github', {})
if gh.get('auth') != 'github-app' or not re.search(rf'^  {re.escape(str(gh.get("app_key_secret")))}\s*=', plat_prod, re.M):
    errors.append('GitHub must be reached as the program\'s GitHub App, whose key the vault holds')

# (7) The release pipeline's sign-in.
wif = settings.get('workload_identity', {})
prov, svc, bind = wif.get('provider', {}), wif.get('service_account', {}), wif.get('binding', {})
if f"aud: {prov.get('audience')}" not in sbom or set(re.findall(r'^\s+aud: (\S+)', sbom, re.M)) != {prov.get('audience')}:
    errors.append('the pipeline\'s ID token must carry the provider\'s audience')
if f"workload_identity_provider={prov.get('name')}" not in sbom or f"service_account={svc.get('name')}" not in sbom:
    errors.append('the pipeline must name the provider and service account the settings define')
if prov.get('issuer') != 'https://gitlab.kestrel.mil':
    errors.append('the provider must trust only KESTREL\'s GitLab')
if 'claims.ref_protected == "true"' not in bind.get('condition', ''):
    errors.append('only jobs on protected refs may sign in')
if set(svc.get('permissions', [])) - {'BOM_UPLOAD', 'PROJECT_CREATION_UPLOAD'}:
    errors.append('the release pipeline may only upload SBOMs and create their projects')
if 'vpmp_clock.py' not in sbom or 'projectTags=$CLOCK,fielded' not in sbom:
    errors.append('the pipeline must tag each release with its VPMP clock and as fielded')

# (7a) The candidate enrichment account, AP-2.11.2 and AP-2.11.3. It may upload, read
# findings, and record analyses, and nothing else, and only from a protected tag.
enr = settings.get('enrichment', {})
esvc, ebind = enr.get('service_account', {}), enr.get('binding', {})
if set(esvc.get('permissions', [])) - {'BOM_UPLOAD', 'PROJECT_CREATION_UPLOAD', 'VIEW_PORTFOLIO', 'VIEW_VULNERABILITY', 'VULNERABILITY_ANALYSIS'}:
    errors.append('the enrichment account may only upload, read findings, and record analyses')
if 'claims.ref_protected == "true"' not in ebind.get('condition', '') or 'claims.ref_type == "tag"' not in ebind.get('condition', ''):
    errors.append('only jobs on protected tags may sign in as the enrichment account')
if f"service_account={esvc.get('name')}" not in sbom or f"projectTags={enr.get('project_tag')}" not in sbom:
    errors.append('the pipeline must enrich each candidate under the enrichment account, tagged as a candidate')
if enr.get('project_tag') == 'fielded':
    errors.append('candidate projects must not carry the fielded tag the ticket rule reads')

# (8) Tickets.
jira = settings.get('notifications', {})
rules = [r for r in jira.get('rules', []) if r.get('group') == 'NEW_VULNERABILITY']
if not rules:
    errors.append('new vulnerabilities must open tickets')
for r in rules:
    if r.get('publisher') != 'jira' or r.get('template') != 'jira-template.peb' or 'fielded' not in r.get('tags', []):
        errors.append(f'{r.get("name")}: must publish to Jira with the KESTREL template, for fielded releases')
    if not os.path.exists(os.path.join(ROOT, *DT, str(r.get('template')))):
        errors.append(f'{r.get("name")}: its template does not exist')
if not re.search(rf'^  {re.escape(str(jira.get("jira", {}).get("token_secret")))}\s*=', plat_prod, re.M):
    errors.append('the service desk token must be held by Platform Prod\'s vault')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Dependency-Track: images from Artifactory by digest, {len(FEEDS)} vulnerability sources under F30, daily analysis, '
      f'database {host[1]} over verified TLS, {len(objects)} vault secrets granted and read, release sign-in on protected tags')
