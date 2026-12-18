"""Export what a production cluster and its vault are running, for the runtime reports.
AP-5.3.1, AP-5.5.1, and AP-5.8.1.

The runtime audit template runs this on the release runner for one production cluster.
It signs in with the job's workload identity, as vault_secret.py does, and writes JSON
files the three reports read:

  pods.json        every pod, with its owner, labels, containers, and the image digest
                   each container actually runs (status.containerStatuses[].imageID)
  namespaces.json  every namespace and its labels
  spcs.json        every SecretProviderClass, which names what the vault mounts
  vault.json       the spoke vault's secret list: names and attributes, never values
  reads.json       each secret's last successful read from the vault's audit log

It reads no Kubernetes Secret, so it never holds a secret's value. The runner identity
needs Azure Kubernetes Service RBAC Reader on the cluster, which excludes Secrets, Key
Vault Reader on the vault, and Log Analytics Reader on the security workspace.

Run in a job: python3.12 runtime_export.py SPOKE OUTDIR
with KUBE_API (the private API server URL), KUBE_CA (its CA file), and LAW_ID (the
workspace ID) set by the job.
"""
import json, os, sys, urllib.parse, urllib.request

AUTHORITY = 'https://login.microsoftonline.us'
# Entra's AKS server application, the audience the API server accepts Entra tokens for.
AKS_SCOPE = '6dae42f8-4368-4678-94ff-3960e28e3630/.default'
VAULT_SUFFIX = 'vault.usgovcloudapi.net'
LAW_API = 'https://api.loganalytics.us'
# A secret's last successful read in the last 400 days, from the vault diagnostic logs the
# secret-use detections already query.
READS_KQL = ('AzureDiagnostics | where TimeGenerated > ago(400d) and ResourceProvider == "MICROSOFT.KEYVAULT" '
             'and OperationName == "SecretGet" and ResultSignature == "OK" and Resource =~ "{vault}" '
             '| extend object = extract("/secrets/([^/]+)", 1, id_s) | summarize last_read = max(TimeGenerated) by object')


def token(scope):
    assertion = open(os.environ['AZURE_FEDERATED_TOKEN_FILE'], encoding='utf-8').read().strip()
    body = urllib.parse.urlencode({
        'client_id': os.environ['AZURE_CLIENT_ID'], 'grant_type': 'client_credentials',
        'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
        'client_assertion': assertion, 'scope': scope}).encode()
    url = f"{AUTHORITY}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30) as r:
        return json.load(r)['access_token']


def get(url, tok, ctx=None, data=None):
    req = urllib.request.Request(url, data=data, headers={'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        return json.load(r)


def kube(path, tok):
    import ssl
    ctx = ssl.create_default_context(cafile=os.environ['KUBE_CA'])
    items, cont = [], ''
    while True:
        page = get(f"{os.environ['KUBE_API']}{path}?limit=500" + (f'&continue={urllib.parse.quote(cont)}' if cont else ''), tok, ctx)
        items += page.get('items', [])
        cont = page.get('metadata', {}).get('continue')
        if not cont:
            return items


def vault_list(vault, tok):
    out, url = [], f'https://{vault}.{VAULT_SUFFIX}/secrets?api-version=7.4'
    while url:
        page = get(url, tok)
        out += [{'name': s['id'].rstrip('/').rsplit('/', 1)[-1], 'attributes': s.get('attributes', {}),
                 'contentType': s.get('contentType'), 'managed': s.get('managed', False)} for s in page.get('value', [])]
        url = page.get('nextLink')
    return out


def main(spoke, outdir):
    os.makedirs(outdir, exist_ok=True)
    vault = f'kv-kestrel-{spoke}'
    k = token(AKS_SCOPE)
    files = {
        'pods.json': kube('/api/v1/pods', k),
        'namespaces.json': kube('/api/v1/namespaces', k),
        'spcs.json': kube('/apis/secrets-store.csi.x-k8s.io/v1/secretproviderclasses', k),
        'vault.json': vault_list(vault, token(f'https://{VAULT_SUFFIX}/.default')),
    }
    q = json.dumps({'query': READS_KQL.format(vault=vault)}).encode()
    res = get(f"{LAW_API}/v1/workspaces/{os.environ['LAW_ID']}/query", token(f'{LAW_API}/.default'), data=q)
    t = res['tables'][0]
    files['reads.json'] = [dict(zip([c['name'] for c in t['columns']], row)) for row in t['rows']]
    for name, body in files.items():
        json.dump({'spoke': spoke, 'items': body}, open(os.path.join(outdir, name), 'w', encoding='utf-8'), indent=1)
    print(f"{spoke}: {len(files['pods.json'])} pods, {len(files['vault.json'])} vault secrets")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: runtime_export.py SPOKE OUTDIR')
    main(*sys.argv[1:])
