"""Probe a release running in stage against the runtime baseline. AP-4.4.2.

The manifest settings are checked by infra/policy/runtime-baseline/runtime.rego. This
script checks the settings only a running release can show, against every interface the
release's copy of the baseline lists with a URL:

  RB-11  The interface negotiates TLS 1.3, or TLS 1.2 with a CNSA suite only where the
         release copy says KMP Section 1 allows it, and refuses TLS 1.2 with an AES-128
         suite.
  RB-12  Content-Security-Policy has default-src 'self', frame-ancestors 'none', and no
         third-party source in any directive.
  RB-13  Strict-Transport-Security with a max-age, and X-Content-Type-Options nosniff.
  RB-14  Every cookie the interface sets is Secure, HttpOnly, and SameSite=Strict.
  RB-15  An unlisted origin gets no CORS grant, and no response grants a wildcard.
  RB-16  Splunk holds the release's sign-in, access decision, privileged action, and
         export events from the stage security tests, which run before this probe.
  RB-17  The common debug and profiler paths are refused, and a malformed request
         returns no stack trace.

A setting the probe cannot evaluate is reported as not evaluated, never as passed, and
conformance.py fails the release on it. The network calls sit behind three functions,
fetch, handshake, and splunk, so test_conformance.py can supply fakes.

Usage: probe.py --release-copy deploy/runtime-baseline.yaml --application NAME --release TAG --out probe.json
SPLUNK_URL and SPLUNK_TOKEN name the search head and the probe's read-only token.
"""
import argparse, json, os, re, socket, ssl, sys, urllib.error, urllib.parse, urllib.request

import yaml

CNSA_TLS12 = {'ECDHE-ECDSA-AES256-GCM-SHA384', 'ECDHE-RSA-AES256-GCM-SHA384'}
WEAK_TLS12 = 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256'
DEBUG_PATHS = ['/debug', '/debug/pprof/', '/actuator', '/actuator/env', '/_profiler', '/console', '/trace', '/server-status']
STACK = re.compile(r'Traceback \(most recent call last\)|goroutine \d+ \[|\bat [\w$.]+\([\w$]+\.java:\d+\)|'
                   r'Exception in thread|panic: |System\.\w+Exception|node_modules/', re.I)
EVENTS = ['sign-in', 'access-decision', 'privileged-action', 'export']
PROBE_ORIGIN = 'https://cors-probe.invalid'


class Response:
    def __init__(self, status, headers, body=''):
        self.status, self.headers, self.body = status, headers, body

    def all(self, name):
        return [v for k, v in self.headers if k.lower() == name.lower()]

    def one(self, name):
        found = self.all(name)
        return found[0] if found else None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(url, method='GET', headers=None, body=None):
    ctx = ssl.create_default_context(cafile=os.environ.get('KESTREL_ROOT_CA'))
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx), _NoRedirect)
    req = urllib.request.Request(url, method=method, headers=headers or {}, data=body)
    try:
        with opener.open(req, timeout=15) as r:
            return Response(r.status, list(r.headers.items()), r.read(65536).decode(errors='replace'))
    except urllib.error.HTTPError as e:
        return Response(e.code, list(e.headers.items()), e.read(65536).decode(errors='replace'))


def handshake(host, port, profile):
    """Negotiate one TLS profile. Returns (version, cipher), or None when the server refuses it."""
    ctx = ssl.create_default_context(cafile=os.environ.get('KESTREL_ROOT_CA'))
    if profile == 'weak-tls12':
        ctx.minimum_version = ctx.maximum_version = ssl.TLSVersion.TLSv1_2
        ctx.set_ciphers(WEAK_TLS12)
    try:
        with socket.create_connection((host, port), timeout=15) as raw, ctx.wrap_socket(raw, server_hostname=host) as s:
            return s.version(), s.cipher()[0]
    except ssl.SSLError:
        return None


def splunk(query):
    """The count of events a search finds, through the search head's export endpoint."""
    data = urllib.parse.urlencode({'search': f'search {query} | stats count', 'output_mode': 'json'}).encode()
    req = urllib.request.Request(os.environ['SPLUNK_URL'].rstrip('/') + '/services/search/jobs/export', data=data,
                                 headers={'Authorization': 'Bearer ' + os.environ['SPLUNK_TOKEN']})
    ctx = ssl.create_default_context(cafile=os.environ.get('KESTREL_ROOT_CA'))
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        rows = [json.loads(line) for line in r.read().decode().splitlines() if line.strip()]
    return int(next((x['result']['count'] for x in rows if 'result' in x), 0))


def result(status, detail):
    return {'status': status, 'detail': detail}


def check_tls(url, values, handshake=handshake):
    u = urllib.parse.urlsplit(url)
    host, port = u.hostname, u.port or 443
    best = handshake(host, port, 'default')
    if best is None:
        return result('not-evaluated', f'{url}: no TLS session could be made')
    version, cipher = best
    if version == 'TLSv1.2' and not (values.get('tls12_allowed') and cipher in CNSA_TLS12):
        return result('fail', f'{url}: negotiated TLS 1.2 with {cipher}, which KMP Section 1 does not allow here')
    if version not in ('TLSv1.3', 'TLSv1.2'):
        return result('fail', f'{url}: negotiated {version}')
    if handshake(host, port, 'weak-tls12') is not None:
        return result('fail', f'{url}: accepts TLS 1.2 with an AES-128 suite')
    return result('pass', f'{url}: {version} with {cipher}, and AES-128 refused')


def csp_problems(csp):
    if not csp:
        return ['no Content-Security-Policy']
    directives = {d.split()[0].lower(): d.split()[1:] for d in csp.split(';') if d.strip()}
    problems = []
    if directives.get('default-src') != ["'self'"]:
        problems.append(f"default-src is {directives.get('default-src')}, not 'self' alone")
    if directives.get('frame-ancestors') != ["'none'"]:
        problems.append(f"frame-ancestors is {directives.get('frame-ancestors')}, not 'none'")
    for name, sources in directives.items():
        for s in sources:
            if not s.startswith("'") and s not in ('data:', 'blob:'):
                problems.append(f'{name} allows {s}')
    return problems


def check_headers(r):
    csp = csp_problems(r.one('Content-Security-Policy'))
    hsts = r.one('Strict-Transport-Security') or ''
    m = re.search(r'max-age=(\d+)', hsts)
    head = []
    if not m or int(m[1]) == 0:
        head.append('no Strict-Transport-Security max-age')
    if (r.one('X-Content-Type-Options') or '').strip().lower() != 'nosniff':
        head.append('no X-Content-Type-Options nosniff')
    return (result('fail', '; '.join(csp)) if csp else result('pass', 'CSP as required'),
            result('fail', '; '.join(head)) if head else result('pass', 'HSTS and nosniff set'))


def check_cookies(responses):
    problems, seen = [], 0
    for r in responses:
        for c in r.all('Set-Cookie'):
            seen += 1
            name = c.split('=', 1)[0].strip()
            attrs = {a.strip().lower() for a in c.split(';')[1:]}
            for need in ('secure', 'httponly', 'samesite=strict'):
                if need not in attrs:
                    problems.append(f'{name} lacks {need}')
    if problems:
        return result('fail', '; '.join(problems))
    return result('pass', f'{seen} cookies, each Secure, HttpOnly, and SameSite=Strict' if seen else 'no cookie set on the probed paths')


def check_cors(url, values, fetch=fetch):
    problems = []
    for method in ('GET', 'OPTIONS'):
        headers = {'Origin': PROBE_ORIGIN}
        if method == 'OPTIONS':
            headers['Access-Control-Request-Method'] = 'GET'
        grant = fetch(url, method, headers).one('Access-Control-Allow-Origin')
        if grant in ('*', PROBE_ORIGIN):
            problems.append(f'{method} grants the unlisted origin {PROBE_ORIGIN} as {grant}')
    for origin in values.get('cors_origins') or []:
        grant = fetch(url, 'GET', {'Origin': origin}).one('Access-Control-Allow-Origin')
        if grant == '*':
            problems.append(f'grants a wildcard to {origin}')
    return result('fail', '; '.join(problems)) if problems else result('pass', 'only listed origins granted')


def check_diagnostics(url, fetch=fetch):
    problems = []
    for p in DEBUG_PATHS:
        r = fetch(url.rstrip('/') + p)
        if r.status < 400 or STACK.search(r.body):
            problems.append(f'{p} answered {r.status}')
    r = fetch(url.rstrip('/') + '/%ff%fe?probe=%00', 'POST', {'Content-Type': 'application/json'}, b'{"unterminated')
    if STACK.search(r.body):
        problems.append('a malformed request returned a stack trace')
    return result('fail', '; '.join(problems)) if problems else result('pass', 'debug paths refused, and no stack trace returned')


def check_logging(application, release, splunk=splunk):
    try:
        missing = [e for e in EVENTS if splunk(f'index=app sourcetype="kestrel:app" app="{application}" '
                                              f'release="{release}" env=stage action="{e}" earliest=-24h') == 0]
    except Exception as e:  # a search head that cannot be reached leaves the setting unevaluated
        return result('not-evaluated', f'Splunk could not be searched: {e}')
    return result('fail', f'no {", ".join(missing)} events from the stage tests') if missing else result('pass', 'all four event kinds in Splunk')


def worst(results):
    for s in ('fail', 'not-evaluated', 'pass'):
        hit = [r for r in results if r['status'] == s]
        if hit:
            return result(s, ' | '.join(r['detail'] for r in hit))
    return result('not-evaluated', 'no interface with a URL to probe')


def probe(values, application, release, fetch=fetch, handshake=handshake, splunk=splunk):
    per = {k: [] for k in ('RB-11', 'RB-12', 'RB-13', 'RB-14', 'RB-15', 'RB-17')}
    for i in values.get('interfaces') or []:
        url = i.get('url')
        if not url:
            continue
        per['RB-11'].append(check_tls(url, values, handshake))
        r = fetch(url)
        csp, head = check_headers(r)
        per['RB-12'].append(csp)
        per['RB-13'].append(head)
        per['RB-14'].append(check_cookies([r, fetch(url.rstrip('/') + '/signin')]))
        per['RB-15'].append(check_cors(url, values, fetch))
        per['RB-17'].append(check_diagnostics(url, fetch))
    out = {k: worst(v) for k, v in per.items()}
    out['RB-16'] = check_logging(application, release, splunk)
    return dict(sorted(out.items()))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--release-copy', required=True)
    ap.add_argument('--application', required=True)
    ap.add_argument('--release', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    values = yaml.safe_load(open(a.release_copy, encoding='utf-8'))['release_values']
    out = probe(values, a.application, a.release)
    json.dump(out, open(a.out, 'w', encoding='utf-8'), indent=1)
    for k, v in out.items():
        print(f"{k} {v['status']:13} {v['detail']}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
