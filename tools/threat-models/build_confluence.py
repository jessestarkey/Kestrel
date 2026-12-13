"""Build Confluence's threat model from the KESTREL libraries. AP-1.4.4.

The model copies one asset per resource the code declares from the libraries, which
build_libraries.py generates from the infrastructure code, then adds Confluence's own
links, data assets, boundaries, and node pools. This script writes the generated files.
The metadata, the abuse cases and security design, and the risk tracking decisions are
written by hand.

Generated, in threat-models/models/modular-apps-repo/confluence/:
  03-tags.yml            the library tags the model uses, after the file's own header
  04-data-assets.yml     the data assets its links and assets carry
  05-tech-assets.yml     each asset, with its library trace and Confluence's links
  06-boundaries.yml      the boundaries the assets sit in
  07-shared-runtimes.yml the node pools and hosts the assets run on

Run from the repository root: python tools/threat-models/build_confluence.py [--check] [--root DIR]
"""
import yaml, glob, os, sys, re, copy
ROOT = (sys.argv[sys.argv.index('--root') + 1] if '--root' in sys.argv
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
M = os.path.join(ROOT, 'threat-models/models')
LIB = os.path.join(M, 'central-security-repo/libraries')
OUT = os.path.join(M, 'modular-apps-repo/confluence')
def load(folder, key):
    d = {}
    for f in sorted(glob.glob(os.path.join(LIB, folder, '*.yml'))):
        for t, a in ((yaml.safe_load(open(f, encoding='utf-8')) or {}).get(key) or {}).items():
            d[a['id']] = (t, copy.deepcopy(a), os.path.basename(f))
    return d
TA, DA, TB, SR = load('05-tech-assets-lib', 'technical_assets'), load('04-data-assets-lib', 'data_assets'), load('06-boundaries-lib', 'trust_boundaries'), load('07-shared-runtimes-lib', 'shared_runtimes')
PAGES, ATT, INPUT, SESS, PAT = 'documentation-pages', 'documentation-attachments', 'user-input', 'human-session-tokens', 'personal-access-tokens'
SEC, WT, LOGS, CMK, IDS, TICK = 'workload-secrets', 'workload-tokens', 'security-logs', 'customer-managed-keys', 'identities', 'tickets'
def link(target, desc, protocol, authn, authz, sent, recv, readonly=False, ip=True, tags=(), usage='business'):
    return {'target': target, 'description': desc, 'protocol': protocol, 'authentication': authn, 'authorization': authz,
            'tags': list(tags), 'vpn': False, 'ip_filtered': ip, 'readonly': readonly, 'usage': usage,
            'data_assets_sent': sent, 'data_assets_received': recv}
def logs(desc='Diagnostic logs sent to the security workspace through Azure Monitor.'):
    return link('law-kestrel-security', desc, 'https', 'token', 'technical-user', [LOGS], [], ip=False, tags=['flow:platform-delivered'], usage='devops')
EDGE_DATA = [PAGES, ATT, INPUT, SESS, PAT]
A = {}  # id -> (processed, stored, links)
A['kestrel-user-browser'] = ([PAGES, ATT, INPUT, SESS], [], {
    'Entra Sign-In': link('entra-id', 'Signs in with CAC through Entra ID and receives the session token.', 'https', 'two-factor', 'none', [INPUT], [SESS], ip=False),
    'Edge Session': link('agw-dmz-edge', 'Reads and edits pages and attachments over TLS through the Boundary Cloud Access Point.', 'https', 'session-id', 'end-user-identity-propagation', [INPUT, SESS, ATT], [PAGES, ATT], ip=False)})
A['kestrel-user-api-client'] = ([PAGES, ATT, INPUT, PAT], [], {
    'REST API': link('agw-dmz-edge', 'Calls Confluence' + chr(39) + 's REST API over TLS with its user' + chr(39) + 's personal access token, through the Boundary Cloud Access Point.', 'https', 'token', 'end-user-identity-propagation', [INPUT, PAT, ATT], [PAGES, ATT], ip=False)})
A['entra-id'] = ([IDS, SESS, WT], [IDS], {'Sign-In Logs': logs('Sign-in and audit logs sent to the security workspace through the tenant' + chr(39) + 's diagnostic setting.')})
A['agw-dmz-edge'] = (EDGE_DATA, [], {
    'Hub Inspection': link('lb-hub-firewalls', 'Re-encrypts each request to Platform Prod over the program PKI, routed to the hub firewalls' + chr(39) + ' load balancer.', 'https', 'none', 'technical-user', [INPUT, SESS, PAT, ATT], [PAGES, ATT]),
    'Gateway Logs': logs()})
A['lb-hub-firewalls'] = (EDGE_DATA, [], {
    'HA Ports to FW1': link('vm-hub-fw1', 'Sends each flow to the first firewall while its health probe passes.', 'https', 'none', 'technical-user', [INPUT, SESS, PAT, ATT], [PAGES, ATT]),
    'HA Ports to FW2': link('vm-hub-fw2', 'Sends each flow to the second firewall while its health probe passes.', 'https', 'none', 'technical-user', [INPUT, SESS, PAT, ATT], [PAGES, ATT])})
for fw in ('vm-hub-fw1', 'vm-hub-fw2'):
    A[fw] = (EDGE_DATA, [], {'Platform Prod Gateway': link('istio-ingress-plat-prod', 'Forwards the inspected flow to Platform Prod' + chr(39) + 's internal ingress gateway under the shared rule base.', 'https', 'none', 'technical-user', [INPUT, SESS, PAT, ATT], [PAGES, ATT]), 'Firewall Logs': link('security-monitoring-platform', 'Sends traffic, threat, configuration, and system logs as syslog over TLS from the management interface to the data center' + chr(39) + 's heavy forwarders (F43). Panorama keeps its own copy.', 'binary-encrypted', 'none', 'none', [LOGS], [], ip=True, usage='devops')})
A['istio-ingress-plat-prod'] = (EDGE_DATA, [], {'Confluence Route': link('confluence-plat-prod', 'Routes requests for Confluence' + chr(39) + 's host name to its namespace over mutual TLS.', 'https', 'client-certificate', 'end-user-identity-propagation', [INPUT, SESS, PAT, ATT], [PAGES, ATT])})
A['confluence-plat-prod'] = ([PAGES, ATT, INPUT, SESS, PAT, SEC, IDS, TICK], [], {
    'Database': link('pe-psql-kestrel-confluence', 'Reads and writes pages, comments, space permissions, and token hashes over TLS that verifies the server' + chr(39) + 's certificate.', 'sql-access-protocol-encrypted', 'credentials', 'technical-user', [PAGES, SEC], [PAGES]),
    'Shared Home': link('pe-stkestrelconfhomeva', 'Reads and writes attachments in the shared home over NFS with encryption in transit.', 'nfs', 'none', 'none', [ATT], [ATT]),
    'Mounted Secrets': link('secrets-csi-plat-prod', 'Reads its database credentials and license from the files the driver mounts.', 'local-file-access', 'none', 'technical-user', [], [SEC]),
    'Application Link to the Service Desk': link('service-desk-plat-prod', 'Shows issue details on pages through the OAuth 2.0 application link, as the signed-in user.', 'https', 'token', 'end-user-identity-propagation', [WT], [TICK], readonly=True)})
A['service-desk-plat-prod'] = ([TICK, PAGES, WT], [], {'Knowledge Base Link': link('confluence-plat-prod', 'Shows knowledge base articles in the service desk through the OAuth 2.0 application link, as the signed-in user.', 'https', 'token', 'end-user-identity-propagation', [WT], [PAGES], readonly=True)})
A['gitlab-runners-plat-prod'] = ([PAGES, SEC, WT], [], {
    'Plan Publishing': link('confluence-plat-prod', 'Publishes generated plans and procedures to their spaces with the publisher account' + chr(39) + 's personal access token.', 'https', 'token', 'technical-user', [PAGES, SEC], []),
    'Publisher Token': link('pe-kv-kestrel-plat-prod', 'Reads the publisher token from the vault with the runner' + chr(39) + 's federated workload identity.', 'https', 'token', 'technical-user', [WT], [SEC], readonly=True)})
A['secrets-csi-plat-prod'] = ([SEC, WT], [], {
    'Spoke Vault': link('pe-kv-kestrel-plat-prod', 'Reads Confluence' + chr(39) + 's secrets with its workload identity token.', 'https', 'token', 'technical-user', [WT], [SEC], readonly=True),
    'Synced Secrets': link('aks-plat-prod', 'Writes the mounted secrets into Kubernetes secrets, which Confluence' + chr(39) + 's pod reads as environment values.', 'https', 'client-certificate', 'technical-user', [SEC], [], tags=['auth:platform-issued'])})
A['aks-plat-prod'] = ([SEC], [SEC], {'Control Plane Logs': logs()})
A['pe-kv-kestrel-plat-prod'] = ([SEC, WT], [], {'Vault': link('kv-kestrel-plat-prod', 'Carries vault requests over Microsoft' + chr(39) + 's backbone.', 'https', 'token', 'technical-user', [WT], [SEC], readonly=True)})
A['kv-kestrel-plat-prod'] = ([SEC, CMK], [SEC, CMK], {'Vault Logs': logs()})
A['pe-psql-kestrel-confluence'] = ([PAGES, SEC], [], {'Database Server': link('psql-kestrel-confluence', 'Carries database sessions over Microsoft' + chr(39) + 's backbone.', 'sql-access-protocol-encrypted', 'credentials', 'technical-user', [PAGES, SEC], [PAGES])})
A['psql-kestrel-confluence'] = ([PAGES], [PAGES], {'Database Logs': logs()})
A['pe-stkestrelconfhomeva'] = ([ATT], [], {'File Share': link('stkestrelconfhomeva', 'Carries NFS sessions over Microsoft' + chr(39) + 's backbone.', 'nfs', 'none', 'none', [ATT], [ATT])})
A['stkestrelconfhomeva'] = ([ATT], [ATT], {'Storage Logs': logs()})
A['confluence-backup-plat-prod'] = ([ATT, WT, SEC, LOGS], [], {
    'Run Summary': link('security-monitoring-platform', 'Posts each run' + chr(39) + 's result, exit code, duration, and file counts to the HTTP Event Collector over F10, with a token limited to the backup index.', 'https', 'token', 'technical-user', [LOGS], [], usage='devops'),
    'Mounted Token': link('secrets-csi-plat-prod', 'Reads its collector token from the file the driver mounts under the job' + chr(39) + 's own identity.', 'local-file-access', 'none', 'technical-user', [], [SEC]),
    'Shared Home Read': link('pe-stkestrelconfhomeva', 'Reads the shared home over NFS from a read-only mount of the same volume Confluence uses.', 'nfs', 'none', 'none', [], [ATT], readonly=True),
    'Backup Copy': link('pe-stkestrelbackupaz', 'Syncs changed files every 15 minutes into the immutable backup store in US Gov Arizona over F49, with its own workload identity, which may write new versions but not delete one.', 'https', 'token', 'technical-user', [ATT], [])})
A['pe-stkestrelbackupaz'] = ([ATT], [], {'Backup Store': link('stkestrelbackupaz', 'Carries blob writes over Microsoft' + chr(39) + 's backbone.', 'https', 'token', 'technical-user', [ATT], [])})
A['stkestrelbackupaz'] = ([ATT], [ATT], {'Storage Logs': logs()})
A['law-kestrel-security'] = ([LOGS], [LOGS], {})
A['security-monitoring-platform'] = ([LOGS], [LOGS], {})
B = {  # boundary id -> (assets inside, nested)
    'azure-government': ([], ['kestrel-cloud', 'azure-paas-services', 'azure-tenant-services']),
    'site-data-center': ([], ['seg-dc-security-monitoring']), 'seg-dc-security-monitoring': (['security-monitoring-platform'], []),
    'kestrel-cloud': ([], ['vnet-dmz', 'vnet-hub', 'vnet-plat-prod', 'vnet-recovery-keys']),
    'vnet-recovery-keys': ([], ['snet-recovery-keys-private-endpoints']), 'snet-recovery-keys-private-endpoints': (['pe-stkestrelbackupaz'], []),
    'azure-paas-services': (['aks-plat-prod', 'kv-kestrel-plat-prod', 'psql-kestrel-confluence', 'stkestrelconfhomeva', 'stkestrelbackupaz', 'law-kestrel-security'], []),
    'azure-tenant-services': (['entra-id'], []),
    'vnet-dmz': ([], ['snet-dmz-edge']), 'snet-dmz-edge': (['agw-dmz-edge'], []),
    'vnet-hub': ([], ['snet-hub-trust']), 'snet-hub-trust': (['lb-hub-firewalls', 'vm-hub-fw1', 'vm-hub-fw2'], []),
    'vnet-plat-prod': ([], ['snet-plat-prod-aks', 'snet-plat-prod-private-endpoints']),
    'snet-plat-prod-private-endpoints': (['pe-kv-kestrel-plat-prod', 'pe-psql-kestrel-confluence', 'pe-stkestrelconfhomeva'], []),
    'snet-plat-prod-aks': ([], ['aks-plat-prod-prod']),
    'aks-plat-prod-prod': ([], ['ns-plat-prod-aks-istio-ingress', 'ns-plat-prod-kube-system', 'ns-plat-prod-confluence', 'ns-plat-prod-service-desk', 'ns-plat-prod-gitlab-runners']),
    'ns-plat-prod-aks-istio-ingress': (['istio-ingress-plat-prod'], []), 'ns-plat-prod-kube-system': (['secrets-csi-plat-prod'], []),
    'ns-plat-prod-confluence': (['confluence-plat-prod', 'confluence-backup-plat-prod'], []), 'ns-plat-prod-service-desk': (['service-desk-plat-prod'], []),
    'ns-plat-prod-gitlab-runners': (['gitlab-runners-plat-prod'], []),
}
R = {'pool-plat-prod-apps': ['istio-ingress-plat-prod', 'secrets-csi-plat-prod', 'confluence-plat-prod', 'confluence-backup-plat-prod', 'service-desk-plat-prod'],
     'pool-plat-prod-runners': ['gitlab-runners-plat-prod'],
     'host-hub-zone1': ['vm-hub-fw1'], 'host-hub-zone2': ['vm-hub-fw2']}
HEAD = lambda kind: ('# ' + '=' * 78 + chr(10) + '# ' + kind + chr(10) + '# Confluence' + chr(10) +
                     '# Copied from the KESTREL libraries, one asset per resource the code declares, with this' + chr(10) +
                     '# application' + chr(39) + 's links and data assets added. Each technical asset keeps its library' + chr(10) +
                     '# trace to the declaration it stands for.' + chr(10) + '# ' + '=' * 78 + chr(10) + chr(10))
def trace_lines(fname, title):
    text = open(os.path.join(LIB, fname[0], fname[1]), encoding='utf-8').read().split(chr(10))
    i = text.index('  ' + title + ':')
    out = []
    while i > 0 and text[i - 1].startswith('  # '):
        i -= 1; out.insert(0, text[i])
    return out
def emit(key, entries):
    lines = [key + ':']
    for title, a, src, traces in entries:
        lines += ['', '  # Source library: ' + src] + traces
        body = yaml.safe_dump({title: a}, sort_keys=False, width=110, allow_unicode=True)
        lines += ['  ' + l if l else l for l in body.rstrip().split(chr(10))]
    return chr(10).join(lines) + chr(10)
OUT_OF_SCOPE = {
    'security-monitoring-platform': 'Splunk is modeled in its own threat model. This model shows only the firewalls sending their logs to it.',
    'service-desk-plat-prod': 'The service desk gets its own threat model when it goes through Application Intake. This model covers only the application link between it and Confluence.',
    'gitlab-runners-plat-prod': 'The runners are modeled with GitLab, in TM-002. This model covers only the job that publishes plans to Confluence and the token it reads.',
}
used_data, tags = set(), set()
tech = []
for i, (proc, stored, links) in A.items():
    t, a, f = TA[i]
    a['data_assets_processed'], a['data_assets_stored'], a['communication_links'] = proc, stored, links
    if i in OUT_OF_SCOPE:
        a['out_of_scope'], a['justification_out_of_scope'] = True, OUT_OF_SCOPE[i]
    used_data |= set(proc) | set(stored)
    for l in links.values():
        used_data |= set(l['data_assets_sent']) | set(l['data_assets_received'])
        tags |= set(l['tags'])
    tags |= set(a.get('tags') or [])
    tech.append((t, a, f, trace_lines(('05-tech-assets-lib', f), t)))
bounds = []
for i, (inside, nested) in B.items():
    t, a, f = TB[i]
    a['technical_assets_inside'], a['trust_boundaries_nested'] = inside, nested
    tags |= set(a.get('tags') or [])
    bounds.append((t, a, f, []))
runs = []
for i, inside in R.items():
    t, a, f = SR[i]
    a['technical_assets_running'] = inside
    tags |= set(a.get('tags') or [])
    runs.append((t, a, f, trace_lines(('07-shared-runtimes-lib', f), t)))
data = []
for i in sorted(used_data):
    t, a, f = DA[i]
    tags |= set(a.get('tags') or [])
    data.append((t, a, f, []))
files = {
    os.path.join(OUT, '04-data-assets.yml'): HEAD('Data Assets') + emit('data_assets', data),
    os.path.join(OUT, '05-tech-assets.yml'): HEAD('Technical Assets') + emit('technical_assets', tech),
    os.path.join(OUT, '06-boundaries.yml'): HEAD('Trust Boundaries') + emit('trust_boundaries', bounds),
    os.path.join(OUT, '07-shared-runtimes.yml'): HEAD('Shared Runtimes') + emit('shared_runtimes', runs),
}
# Tags: keep the file's header and each tag's library comment.
lib_tags = {}
for line in open(os.path.join(LIB, '03-tags-lib.yml'), encoding='utf-8'):
    m = re.match(r'  - ([a-z]+:[a-z0-9-]+)', line)
    if m:
        lib_tags[m.group(1)] = line.rstrip()
tf = os.path.join(OUT, '03-tags.yml')
head = open(tf, encoding='utf-8').read().split('tags_available:')[0]
files[tf] = head + 'tags_available:' + chr(10) + chr(10).join(lib_tags[t] for t in sorted(tags)) + chr(10)
if '--check' in sys.argv:
    stale = [p for p, t in files.items() if not os.path.exists(p) or open(p, encoding='utf-8').read() != t]
    if stale:
        sys.exit('stale Confluence model files: ' + ', '.join(os.path.relpath(p, ROOT) for p in stale) + ' (run python tools/threat-models/build_confluence.py)')
    print(f'Confluence model: {len(files)} generated files match the libraries')
else:
    for p, t in files.items():
        open(p, 'w', encoding='utf-8', newline=chr(10)).write(t)
    print(len(tech), 'assets', len(bounds), 'boundaries', len(runs), 'runtimes', len(data), 'data assets', len(tags), 'tags')
