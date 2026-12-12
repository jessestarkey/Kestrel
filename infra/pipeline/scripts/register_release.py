"""Complete an application's Assets record as part of its release. AP-4.7.1.

The release pipeline runs this before the release key signs anything. It reads the
application's record from Jira Service Management Assets and refuses the release unless
the record exists, is a first-party application, and is in development or already
fielded. A proposed record means intake has not approved the application, and a retired
one means it was decommissioned. It then writes the release's facts to the record and
moves it to fielded:

  version, environment, endpoints, repository, commit, image digest, and fielded date

Owner, mission criticality, and classification are never written here. They come from intake
and from infra/inventory/tagging.yaml, and AP-4.7.2's check keeps them current.

Usage, from the release pipeline:
  python register_release.py KEY
with RELEASE_VERSION, RELEASE_ENVIRONMENT, RELEASE_ENDPOINTS, CI_PROJECT_URL,
CI_COMMIT_SHA, and IMAGE (by digest) in the environment, and JIRA_URL and JIRA_TOKEN set
from Key Vault. JIRA_TOKEN is a Jira personal access token, sent as a bearer token.

Assets REST, as Atlassian documents it for Data Center: GET /rest/assets/1.0/object/{id}
reads a record, and PUT /rest/assets/1.0/object/{id} with an objectTypeId and an
attributes list updates it. Each attribute names its objectTypeAttributeId, which this
script looks up by name from the object type's attribute list. The attribute IDs, and
reading an object by its key rather than its numeric ID, are confirmed against the
instance when it is built [CONFIRM].
"""
import datetime as dt, json, os, re, sys, urllib.request

WRITES = ['lifecycle', 'version', 'environment', 'endpoints', 'repository', 'commit', 'image', 'fielded']


def decide(record, release, today):
    """Return the attributes to write for this release, or raise ValueError to refuse it."""
    if record is None:
        raise ValueError('the application has no Assets record, so intake never opened one')
    if record.get('origin') != 'first-party':
        raise ValueError(f"{record.get('assets')} is {record.get('origin')}, and only first-party applications release here")
    life = record.get('lifecycle')
    if life == 'proposed':
        raise ValueError(f"{record.get('assets')} is still proposed, so intake has not approved it")
    if life == 'retired':
        raise ValueError(f"{record.get('assets')} was retired, so it cannot be released again")
    if life not in ('in development', 'fielded'):
        raise ValueError(f"{record.get('assets')} has an unknown lifecycle state: {life}")
    for k in ('version', 'environment', 'endpoints', 'repository', 'commit', 'image'):
        if not release.get(k):
            raise ValueError(f'the release does not say its {k}')
    if not re.fullmatch(r'artifactory\.kestrel\.mil/\S+@sha256:[0-9a-f]{64}', release['image']):
        raise ValueError(f"the image must be in Artifactory, by digest: {release['image']}")
    out = {k: release[k] for k in ('version', 'environment', 'endpoints', 'repository', 'commit', 'image')}
    out['lifecycle'] = 'fielded'
    out['fielded'] = today.isoformat()
    return out


def _call(method, url, token, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(key):
    base, token = os.environ['JIRA_URL'].rstrip('/'), os.environ['JIRA_TOKEN']
    try:
        obj = _call('GET', f'{base}/rest/assets/1.0/object/{key}', token)
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        obj = None
    record = None
    if obj:
        record = {'assets': obj.get('objectKey')}
        for a in obj.get('attributes', []):
            name = a['objectTypeAttribute']['name']
            vals = a.get('objectAttributeValues') or [{}]
            record[name] = vals[0].get('value')
    release = {
        'version': os.environ.get('RELEASE_VERSION'), 'environment': os.environ.get('RELEASE_ENVIRONMENT'),
        'endpoints': os.environ.get('RELEASE_ENDPOINTS'), 'repository': os.environ.get('CI_PROJECT_URL'),
        'commit': os.environ.get('CI_COMMIT_SHA'), 'image': os.environ.get('IMAGE'),
    }
    try:
        writes = decide(record, release, dt.date.today())
    except ValueError as e:
        sys.exit(f'release refused: {e}')
    type_id = obj['objectType']['id']
    ids = {a['name']: a['id'] for a in _call('GET', f'{base}/rest/assets/1.0/objecttype/{type_id}/attributes', token)}
    attrs = [{'objectTypeAttributeId': ids[k], 'objectAttributeValues': [{'value': v}]} for k, v in writes.items()]
    _call('PUT', f"{base}/rest/assets/1.0/object/{obj['id']}", token, {'objectTypeId': type_id, 'attributes': attrs})
    print(f"{key} fielded at {writes['version']} in {writes['environment']}")


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: python register_release.py KEY')
    main(sys.argv[1])
