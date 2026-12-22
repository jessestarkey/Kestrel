"""Promote the backtested detection rules to Enterprise Security. DE-1.3.6.

The detection-deploy job runs this after backtest.py judges the plan. It reads the
rendered kestrel_detections app and sends Splunk's saved search REST endpoint one request
per new or changed rule, and one deletion per removed rule, under the
kestrel_detection_deployer role. Every other app setting reaches the search head through
deploy-splunk.yml as before. requests() is the pure part, which test_deploy_detections.py
exercises, and send() is the live part.

  python deploy_detections.py plan.json             prints the requests
  python deploy_detections.py plan.json --send URL  sends them, with SPLUNK_DEPLOY_TOKEN set
"""
import json, os, re, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(HERE, 'apps', 'kestrel_detections', 'default', 'savedsearches.conf')
ENDPOINT = '/servicesNS/nobody/kestrel_detections/saved/searches'


def stanzas(text):
    """The rendered saved searches, by stanza name, each a dict of its settings."""
    out, cur = {}, None
    for line in text.splitlines():
        m = re.match(r'^\[(.+)\]$', line)
        if m:
            cur = out.setdefault(m.group(1), {})
        elif cur is not None and ' = ' in line:
            k, v = line.split(' = ', 1)
            cur[k] = v
    return out


def requests(plan, text):
    """(method, path, body) for each rule the plan promotes or removes."""
    conf = stanzas(text)
    out = []
    for j in plan['jobs']:
        name = f"KESTREL - {j['rule']}"
        if name not in conf:
            raise SystemExit(f'{name}: not in the rendered app, run render.py')
        settings = dict(conf[name])
        if j['new']:
            out.append(('POST', ENDPOINT, dict(settings, name=name)))
        else:
            out.append(('POST', f"{ENDPOINT}/{urllib.parse.quote(name, safe='')}", settings))
    for r in plan['removed']:
        out.append(('DELETE', f"{ENDPOINT}/{urllib.parse.quote('KESTREL - ' + r, safe='')}", None))
    return out


def send(reqs, base, token):
    for method, path, body in reqs:
        data = urllib.parse.urlencode(body).encode() if body else None
        req = urllib.request.Request(base + path, data=data, method=method, headers={'Authorization': f'Bearer {token}'})
        urllib.request.urlopen(req, timeout=60).read()


if __name__ == '__main__':
    reqs = requests(json.load(open(sys.argv[1], encoding='utf-8')), open(CONF, encoding='utf-8').read())
    if '--send' in sys.argv:
        send(reqs, sys.argv[sys.argv.index('--send') + 1], os.environ['SPLUNK_DEPLOY_TOKEN'])
    print(json.dumps([{'method': m, 'path': p} for m, p, _ in reqs], indent=1))
