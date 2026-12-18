"""File evidence records in the program evidence repository. CO-1.3.1.

The evidence filing job runs this on the default branch after each merge, with the paths
the merge changed under evidence/. Each file is written to the repository's container at
its own path, with blob metadata holding the tags check.py --manifest gives its record:
activity, outcome, controls, date, and assessment cycle. An attachment, such as a STIG
checklist, carries its activity record's tags. A changed record is written again, and
the repository's versioning keeps the earlier version beside it.

The job signs in with its runner's workload identity: it exchanges the projected service
account token for an Entra token for Azure Storage, so it holds no secret. Fleet and OT
evidence is entered by hand after each maintenance window, through the same container.

Run from the repository root:
  python tools/evidence/file.py --dry-run PATH...   (show what would be written)
  python tools/evidence/file.py PATH...             (in the filing job)
"""
import json, os, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ACCOUNT = 'https://stkestrelevidenceva.blob.core.usgovcloudapi.net'
CONTAINER = 'evidence'
LOGIN = 'https://login.microsoftonline.us'
API_VERSION = '2021-08-06'


def tags():
    """Each evidence file's tags, from the check's manifest. The check must pass first."""
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'evidence', 'check.py'), '--manifest'], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f'The evidence check fails, so nothing is filed:\n{r.stdout}{r.stderr}')
    return {m['record']: m for m in json.loads(r.stdout)}


def metadata(path, manifest):
    """The record's own tags, or for an attachment, its activity record's tags."""
    m = manifest.get(path) or manifest.get(f"{path.rsplit('/', 1)[0]}/README.md")
    if not m:
        sys.exit(f'{path}: not under an activity with an evidence record')
    return {'activity': m['activity'], 'outcome': m['outcome'], 'controls': ', '.join(m['controls']) or 'None',
            'evidence_date': m['date'], 'cycle': m['cycle']}


def token():
    """An Entra token for Azure Storage, from the runner's federated token."""
    body = urllib.parse.urlencode({
        'grant_type': 'client_credentials',
        'client_id': os.environ['AZURE_CLIENT_ID'],
        'scope': 'https://storage.azure.com/.default',
        'client_assertion_type': 'urn:ietf:params:oauth:client-assertion-type:jwt-bearer',
        'client_assertion': open(os.environ['AZURE_FEDERATED_TOKEN_FILE'], encoding='utf-8').read().strip(),
    }).encode()
    url = f"{LOGIN}/{os.environ['AZURE_TENANT_ID']}/oauth2/v2.0/token"
    with urllib.request.urlopen(urllib.request.Request(url, data=body, method='POST')) as r:
        return json.load(r)['access_token']


def put(path, meta, bearer):
    data = open(os.path.join(ROOT, path), 'rb').read()
    headers = {'Authorization': f'Bearer {bearer}', 'x-ms-version': API_VERSION, 'x-ms-blob-type': 'BlockBlob',
               'Content-Length': str(len(data))} | {f'x-ms-meta-{k}': v for k, v in meta.items()}
    url = f'{ACCOUNT}/{CONTAINER}/{urllib.parse.quote(path)}'
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method='PUT', headers=headers)) as r:
        return r.headers.get('x-ms-version-id')


if __name__ == '__main__':
    dry = '--dry-run' in sys.argv
    paths = [p.replace(os.sep, '/') for p in sys.argv[1:] if not p.startswith('--')]
    paths = [p for p in paths if p.startswith('evidence/') and p.count('/') >= 2 and os.path.exists(os.path.join(ROOT, p))]
    manifest = tags()
    planned = [(p, metadata(p, manifest)) for p in paths]
    bearer = None if dry or not planned else token()
    for p, meta in planned:
        if dry:
            print(f"would file {p}: {'; '.join(f'{k}={v}' for k, v in meta.items())}")
        else:
            print(f'filed {p} as version {put(p, meta, bearer)}')
    print(f"{len(planned)} evidence files {'to file' if dry else 'filed'}")
