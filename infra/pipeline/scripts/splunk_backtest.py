"""Read the live rule versions, and run each planned backtest job, on the Enterprise
Security head. DE-1.3.6, under infra/splunk/backtest.py.

  deployed  lists every KESTREL saved search in the detection app, with the version its
            search carries as kestrel_rule_version, so the plan compares against what is
            live rather than a remembered commit.
  run       runs each planned job as a blocking search and reports its rows. A job that
            Splunk refuses, or that ends in a failed state, is reported as not run, which
            backtest.py judge treats as a failure.
Both run under the kestrel_detection_deployer token, so the searches read only the
detection indexes. Only the standard library is used.

Run in a job:
  python3.12 splunk_backtest.py deployed https://HEAD:8089 > deployed.json
  python3.12 splunk_backtest.py run plan.json https://HEAD:8089 > results.json
Environment: SPLUNK_DEPLOY_TOKEN
"""
import json, os, re, sys, urllib.parse, urllib.request

APP = '/servicesNS/nobody/kestrel_detections/saved/searches'
PREFIX = 'KESTREL - '


def call(base, path, token, body=None):
    data = urllib.parse.urlencode(body).encode() if body else None
    req = urllib.request.Request(base + path, data=data, headers={'Authorization': f'Bearer {token}'})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.load(r)


def live_versions(entries):
    """Each KESTREL rule's name and version, from the saved search entries Splunk returns."""
    out = {}
    for e in entries:
        if e['name'].startswith(PREFIX) and e.get('acl', {}).get('app') == 'kestrel_detections':
            m = re.search(r'kestrel_rule_version="([0-9a-f]+)"', e['content'].get('search', ''))
            out[e['name'][len(PREFIX):]] = m.group(1) if m else None
    return out


def deployed(base, token):
    return live_versions(call(base, f'{APP}?output_mode=json&count=0', token)['entry'])


def run(plan, base, token):
    out = {}
    for j in plan['jobs']:
        try:
            sid = call(base, '/services/search/jobs?output_mode=json', token, j['job'])['sid']
            job = call(base, f'/services/search/jobs/{sid}?output_mode=json', token)['entry'][0]['content']
            out[j['rule']] = {'ran': not job.get('isFailed', False), 'rows': int(job.get('resultCount', 0))}
        except Exception as e:  # a refused search is a failed backtest, not a crash
            out[j['rule']] = {'ran': False, 'rows': 0, 'error': str(e)}
    return out


if __name__ == '__main__':
    token = os.environ['SPLUNK_DEPLOY_TOKEN']
    if sys.argv[1] == 'deployed':
        print(json.dumps(deployed(sys.argv[2], token), indent=1))
    else:
        print(json.dumps(run(json.load(open(sys.argv[2], encoding='utf-8')), sys.argv[3], token), indent=1))
