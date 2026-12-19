"""Find the API routes answering in production that no registered schema declares. AP-5.7.1.

The api-discovery job in the daily runtime audit runs this in two steps.

  export   queries the security workspace for the last 30 days of calls, summarized by
           host, method, path, and status, from three places: the DMZ edge's access log
           (AGWAccessLogs), API Management's gateway log (ApiManagementGatewayLogs), and
           the mesh sidecars' access logs (ContainerLogV2, container istio-proxy). The
           sidecars log every east-west call, and a gRPC call's path is its
           /package.Service/Method, so the inventory holds methods, not one route.
  compare  matches every call that answered against apis.yaml and raises a finding for:
             unknown-host     a host serving traffic that no API entry names
             undocumented     a route no entry's schema declares
             retired-version  a call answered under a version the entry retired
             unused-route     a declared route with no call in 30 days, for its owner to
                              confirm or retire
           Each finding names the owning team. A response of 404, 405, or 501 means the
           route does not answer, so it is not counted.

The job fails when it raises a finding, and Splunk raises the failure to the Security
Team, who route each finding to its owner. The job only reports, and the owner decides
whether to document, retire, or block the route.

Run in a job:
    python3 api_discovery.py export observed.json          (needs LAW_ID and the workload identity)
    python3 api_discovery.py compare observed.json [apis.yaml] --findings api-findings.json
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
NOT_ANSWERING = {404, 405, 501}
LAW_API = 'https://api.loganalytics.us'
KQL = {
    'appgw': 'AGWAccessLogs | where TimeGenerated > ago(30d) '
             '| summarize calls=count() by host=tolower(Host), method=HttpMethod, path=tostring(split(RequestUri, "?")[0]), status=HttpStatus',
    'apim': 'ApiManagementGatewayLogs | where TimeGenerated > ago(30d) | extend u=parse_url(Url) '
            '| summarize calls=count() by host=tolower(tostring(u.Host)), method=Method, path=tostring(u.Path), status=ResponseCode',
    'mesh': 'ContainerLogV2 | where TimeGenerated > ago(30d) and ContainerName == "istio-proxy" '
            '| extend j=parse_json(LogMessage) | where isnotempty(j.path) '
            '| summarize calls=count() by host=tolower(tostring(split(tostring(j.authority), ":")[0])), '
            'method=tostring(j.method), path=tostring(split(tostring(j.path), "?")[0]), status=toint(j.response_code)',
}


def route_matcher(route):
    """(method or None for any, compiled path regex) for one declared route."""
    if route.startswith('/'):                      # gRPC: /package.Service/Method, always POST
        return 'POST', re.compile(re.escape(route) + '$')
    method, path = route.split(' ', 1)
    pat = re.escape(path).replace(r'\*', '.*')
    pat = re.sub(r'\\\{[^}]+\\\}', '[^/]+', pat)
    return (None if method == 'ANY' else method), re.compile('^' + pat + '$')


def compile_inventory(inv):
    hosts = {}
    for e in inv['apis']:
        e = dict(e, matchers=[route_matcher(r) for r in e['routes']])
        for h in e['hosts']:
            hosts.setdefault(h.lower(), []).append(e)
    return hosts


def declared(entries, method, path):
    for e in entries:
        for r, (m, rx) in zip(e['routes'], e['matchers']):
            if (m is None or m == method.upper()) and rx.match(path):
                return e, r
    return None, None


def compare(observed, inv):
    hosts = compile_inventory(inv)
    findings, used = [], set()
    for c in observed:
        if int(c.get('status') or 0) in NOT_ANSWERING:
            continue
        host, method, path = c['host'].lower(), c['method'], c['path'] or '/'
        entries = hosts.get(host)
        if not entries:
            findings.append({'kind': 'unknown-host', 'host': host, 'route': f'{method} {path}', 'calls': c['calls'],
                             'source': c['source'], 'owner': 'Security Team, to find the owner'})
            continue
        retired = [e for e in entries if any(path.startswith(p) for p in e.get('retired', []))]
        if retired:
            findings.append({'kind': 'retired-version', 'api': retired[0]['id'], 'host': host, 'route': f'{method} {path}',
                             'calls': c['calls'], 'source': c['source'], 'owner': retired[0]['owner']})
            continue
        e, r = declared(entries, method, path)
        if e:
            used.add((e['id'], r))
        else:
            findings.append({'kind': 'undocumented', 'api': entries[0]['id'], 'host': host, 'route': f'{method} {path}',
                             'calls': c['calls'], 'source': c['source'], 'owner': entries[0]['owner']})
    for e in inv['apis']:
        if not e.get('observed_by'):
            continue
        for r in e['routes']:
            if '*' not in r and (e['id'], r) not in used:
                findings.append({'kind': 'unused-route', 'api': e['id'], 'route': r, 'calls': 0, 'owner': e['owner']})
    return findings


def export(out):
    sys.path.insert(0, os.path.join(HERE, '..', 'pipeline', 'scripts'))
    from runtime_export import get, token  # noqa: E402
    tok, rows = token(f'{LAW_API}/.default'), []
    for source, q in KQL.items():
        res = get(f"{LAW_API}/v1/workspaces/{os.environ['LAW_ID']}/query", tok, data=json.dumps({'query': q}).encode())
        t = res['tables'][0]
        cols = [c['name'] for c in t['columns']]
        rows += [dict(zip(cols, r), source=source) for r in t['rows']]
    json.dump(rows, open(out, 'w', encoding='utf-8'), indent=1)
    print(f'{len(rows)} distinct calls exported')


def main():
    args = sys.argv[1:]
    if args[0] == 'export':
        return export(args[1])
    findings_path = args[args.index('--findings') + 1] if '--findings' in args else 'api-findings.json'
    pos = [a for a in args[1:] if not a.startswith('--') and a != findings_path]
    inv = yaml.safe_load(open(pos[1] if len(pos) > 1 else os.path.join(HERE, 'apis.yaml'), encoding='utf-8'))
    found = compare(json.load(open(pos[0], encoding='utf-8')), inv)
    json.dump(found, open(findings_path, 'w', encoding='utf-8'), indent=2)
    for f in found:
        print(f"{f['kind']}: {f.get('api', f.get('host'))} {f['route']}, {f['calls']} calls, to {f['owner']}")
    print(f'{len(found)} findings' if found else 'every route answering in production is declared and in use')
    sys.exit(1 if found else 0)


if __name__ == '__main__':
    main()
