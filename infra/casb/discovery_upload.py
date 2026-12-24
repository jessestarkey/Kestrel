"""Upload a day of egress firewall traffic to Defender for Cloud Apps discovery. ID-1.6.2,
under AMP Section 12 and infra/casb/casb.yaml.

The daily job runs this on the security monitoring host after Splunk writes each
firewall's export. For each data source in casb.yaml it makes the Cloud Discovery API's
three calls, as Microsoft documents them:
  (1) GET  /api/v1/discovery/upload_url/?filename=NAME&source=SOURCE   returns an upload URL
  (2) PUT  the upload URL, with x-ms-blob-type: BlockBlob for a file under 64 MB
  (3) POST /api/v1/discovery/done_upload/ with uploadUrl and inputStreamName, which adds
      the file to that data source's continuous report rather than a snapshot
A file over 64 MB is refused here, so a larger day goes to the Security Team rather than
being split silently. The job signs in with the host's managed identity, which holds only
the Discovery.manage application permission, so it holds no API token.

Run on the security monitoring host:
  python3 infra/casb/discovery_upload.py EXPORT_DIR          (each file named DATA_SOURCE.log)
  python3 infra/casb/discovery_upload.py --dry-run EXPORT_DIR
"""
import json, os, sys, urllib.parse, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
# Defender for Cloud Apps' application ID, the audience its API tokens carry.
AUDIENCE = '05a65629-4c1b-48c1-a78b-804c4abdd4af'
MAX_BYTES = 64 * 1024 * 1024


def register():
    return yaml.safe_load(open(os.path.join(HERE, 'casb.yaml'), encoding='utf-8'))


def plan(export_dir, reg=None):
    """The three calls for each data source with an export file, without making them."""
    reg = reg or register()
    api = reg['discovery']['upload']['api_url']
    out = []
    for ds in reg['discovery']['data_sources']:
        path = os.path.join(export_dir, f"{ds['name']}.log")
        if not os.path.exists(path):
            out.append({'data_source': ds['name'], 'error': f'no export file {path}'})
            continue
        size = os.path.getsize(path)
        if size >= MAX_BYTES:
            out.append({'data_source': ds['name'], 'error': f'{size} bytes is over the single-request limit of {MAX_BYTES}'})
            continue
        name = os.path.basename(path)
        out.append({'data_source': ds['name'], 'file': path, 'bytes': size,
                    'initiate': f"{api}/api/v1/discovery/upload_url/?" + urllib.parse.urlencode({'filename': name, 'source': ds['source']}),
                    'finalize': f'{api}/api/v1/discovery/done_upload/',
                    'finalize_body': {'uploadUrl': '<from initiate>', 'inputStreamName': ds['name']}})
    return out


def token():
    """A token for the API from the host's Azure Arc agent, by the same challenge the AI
    gateway's callers use."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'ai'))
    import review_assist
    return review_assist.token(AUDIENCE)


def upload(step, bearer):
    auth = {'Authorization': f'Bearer {bearer}'}
    got = json.load(urllib.request.urlopen(urllib.request.Request(step['initiate'], headers=auth), timeout=60))
    url = got['url']
    headers = {'x-ms-blob-type': 'BlockBlob'} if got.get('provider') == 'azure' else {}
    with open(step['file'], 'rb') as f:
        urllib.request.urlopen(urllib.request.Request(url, data=f.read(), method='PUT', headers=headers), timeout=600)
    body = json.dumps(dict(step['finalize_body'], uploadUrl=url)).encode()
    urllib.request.urlopen(urllib.request.Request(step['finalize'], data=body, method='POST',
                                                  headers={**auth, 'Content-Type': 'application/json'}), timeout=60)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    steps = plan(args[0])
    bad = [s for s in steps if 'error' in s]
    if '--dry-run' in sys.argv:
        print(json.dumps(steps, indent=1))
    else:
        bearer = token()
        for s in steps:
            if 'error' not in s:
                upload(s, bearer)
                print(f"{s['data_source']}: {s['bytes']} bytes uploaded to its continuous report")
    for s in bad:
        print(f"{s['data_source']}: {s['error']}", file=sys.stderr)
    sys.exit(1 if bad else 0)
