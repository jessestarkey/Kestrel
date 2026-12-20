"""Run one API's security tests against its stage deployment. AP-3.4.1 to AP-3.4.4,
under ASP Section 5.

The cases come from two files. The runtime API inventory (infra/inventory/apis.yaml)
gives the API's declared routes and retired versions, and infra/pipeline/api-tests.yaml
gives its stage target, its scan identities, its limit, its object fixtures, and the
abuse sequences that run against it. plan() builds every case, and evaluate() judges
each answer, so both are tested without a network. A case fails when:

  contract     an undeclared method on a declared path, or a retired version, answers
               the allowed identity with anything but 404, 405, or 410 (AP-3.4.1)
  access       an anonymous call is not refused with 401, or a denied identity's call,
               or a call for an object the caller does not own, is served (AP-3.4.2)
  rate         an identity's calls above its limit are never throttled with 429, or the
               throttled answer leaks detail (AP-3.4.3)
  injection    a payload in a declared path parameter draws a server error, an error
               signature, or a delay as long as a timing payload asks for. GitLab API
               Fuzzing sends its own payloads into the bodies and query parameters the
               schema declares (AP-3.4.3)
  sequence     a step of an abuse sequence is served when it should be refused, or a
               concurrent step succeeds more often than allowed (AP-3.4.4)

Every result is written to --out, and the job fails on any failed case. The Security
Team triages each failure as a finding under ASP Section 5.

Usage, in a job, with STAGE_ID_TOKEN and AZURE_TENANT_ID set:
  python3.12 api_tests.py API --out api-tests-report.json
"""
import argparse, concurrent.futures, json, os, re, sys, time, urllib.error, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
UNDECLARED_OK = {404, 405, 410}


def load(inventory=None, tests=None):
    inv = yaml.safe_load(open(inventory or os.path.join(INFRA, 'inventory', 'apis.yaml'), encoding='utf-8'))
    cfg = yaml.safe_load(open(tests or os.path.join(INFRA, 'pipeline', 'api-tests.yaml'), encoding='utf-8'))
    return inv, cfg


def fill(path, fixture):
    """A route's path with each {name} replaced from the fixture, or a placeholder value."""
    return re.sub(r'\{(\w+)\}', lambda m: str((fixture or {}).get(m.group(1), f'kestrel-test-{m.group(1)}')), path)


def split(route):
    method, _, path = route.partition(' ')
    return method, path


def plan(api, inventory, cfg):
    """Every case for one API, in the order they run."""
    entry = next(e for e in inventory['apis'] if e['id'] == api)
    t = next(e for e in cfg['apis'] if e['api'] == api)
    if t.get('pending'):
        raise ValueError(f"{api} waits on {t['pending']}")
    fixture = {k: v for o in t.get('objects') or [] for k, v in (o.get('fixture') or {}).items()}
    routes = [r for r in entry['routes'] if ' ' in r]
    allowed = next(i for i, v in t['identities'].items() if v.get('allowed'))
    cases = []
    declared = {}
    for r in routes:
        m, p = split(r)
        declared.setdefault(p, set()).add(m)
    for p, methods in sorted(declared.items()):
        for m in sorted({'GET', 'POST', 'PUT', 'DELETE'} - methods):
            cases.append({'kind': 'contract', 'as': allowed, 'method': m, 'path': fill(p, fixture), 'expect': sorted(UNDECLARED_OK)})
    for old in entry.get('retired') or []:
        cases.append({'kind': 'contract', 'as': allowed, 'method': 'GET', 'path': old, 'expect': sorted(UNDECLARED_OK)})
    denied = [i for i, v in t['identities'].items() if not v.get('allowed')]
    for r in routes:
        m, p = split(r)
        cases.append({'kind': 'access', 'as': None, 'method': m, 'path': fill(p, fixture), 'expect': cfg['refusals']['anonymous']})
        for i in denied:
            cases.append({'kind': 'access', 'as': i, 'method': m, 'path': fill(p, fixture), 'expect': cfg['refusals']['denied']})
    for o in t.get('objects') or []:
        m, p = split(o['route'])
        cases.append({'kind': 'access', 'as': o['as'], 'method': m, 'path': fill(p, o.get('fixture')), 'expect': cfg['refusals']['denied'],
                      'note': f"an object {o['owner']} owns"})
    lim = t['rate_limit']
    first = next((r for r in routes if r.startswith('GET ')), routes[0])
    cases.append({'kind': 'rate', 'as': allowed, 'method': split(first)[0], 'path': fill(split(first)[1], fixture),
                  'count': lim['per_minute'] + 10, 'limit': lim['per_minute']})
    for r in routes:
        m, p = split(r)
        for name in re.findall(r'\{(\w+)\}', p):
            for family, payloads in cfg['injection']['families'].items():
                for pl in payloads:
                    cases.append({'kind': 'injection', 'as': allowed, 'method': m, 'family': family,
                                  'path': fill(p, {**fixture, name: urllib.request.quote(pl, safe='')}), 'payload': pl})
    for kind in t.get('schema_cases') or []:
        m, p = split(routes[0])
        who = denied[0] if kind == 'field-authorization' and denied else allowed
        cases.append({'kind': 'schema', 'case': kind, 'as': who, 'method': 'POST', 'path': SCHEMA_PATHS.get(kind, p),
                      'body': schema_body(kind, t)})
    for s in cfg.get('sequences') or []:
        if s['api'] != api or s.get('pending'):
            continue
        for st in s['steps']:
            m, p = split(st['request'])
            c = {'kind': 'sequence', 'sequence': s['id'], 'class': st.get('class'), 'as': st['as'], 'method': m,
                 'path': fill(p, fixture), 'body': st.get('body')}
            if 'expect_successes' in st:
                c.update(parallel=st.get('parallel', 1), expect_successes=st['expect_successes'])
            else:
                c['expect'] = st['expect']
            cases.append(c)
    return cases


# The GraphQL and gRPC cases. AP-3.4.1. Each is refused, or answered with an error, by an
# API that hides its schema, bounds query depth and batching, and authorizes each field.
SCHEMA_PATHS = {'reflection': '/grpc.reflection.v1.ServerReflection/ServerReflectionInfo'}


def schema_body(kind, entry):
    if kind == 'introspection':
        return {'query': '{ __schema { types { name } } }'}
    if kind == 'depth':
        return {'query': '{ a ' + '{ a ' * 25 + '}' * 26}
    if kind == 'batching':
        return [{'query': '{ __typename }'}] * 50
    if kind == 'field-authorization':
        return {'query': entry.get('field_query', '{ __typename }')}
    return None


def leaks(body, patterns):
    return [p for p in patterns if re.search(p, body or '')]


def evaluate(case, answers, cfg):
    """None when the case passes, else why it failed. answers is a list of (status, body, seconds)."""
    k = case['kind']
    if k in ('contract', 'access') or (k == 'sequence' and 'expect' in case):
        status, body, _ = answers[0]
        if status not in case['expect']:
            return f"{case['method']} {case['path']} as {case['as'] or 'anonymous'} answered {status}, expected {case['expect']}"
        return None
    if k == 'schema':
        status, body, _ = answers[0]
        served = 200 <= status < 300 and '"errors"' not in (body or '')
        if case['case'] == 'introspection' and served and '__schema' in (body or ''):
            return 'introspection answered with the schema'
        if case['case'] == 'batching' and served and (body or '').lstrip().startswith('['):
            return 'a batch of 50 queries was answered in one request'
        if case['case'] in ('depth', 'field-authorization') and served:
            return f"the {case['case']} query was served when it should have been refused"
        if case['case'] == 'reflection' and status == 200:
            return 'gRPC server reflection answered'
        return None
    if k == 'sequence':
        ok = sum(1 for s, _, _ in answers if 200 <= s < 300)
        if ok > case['expect_successes']:
            return f"{case['method']} {case['path']} succeeded {ok} times in parallel, at most {case['expect_successes']} allowed"
        return None
    if k == 'rate':
        throttled = [(s, b) for s, b, _ in answers if s == 429]
        if not throttled:
            return f"{len(answers)} calls in a minute against a limit of {case['limit']} were never throttled"
        if sum(1 for s, _, _ in answers[:case['limit']] if s == 429):
            return f"calls under the limit of {case['limit']} were throttled, so the limit is not per identity as declared"
        found = sorted({p for _, b in throttled for p in leaks(b, cfg['leak_patterns'])})
        return f"the throttled answer leaks {found}" if found else None
    if k == 'injection':
        status, body, seconds = answers[0]
        if status >= 500:
            return f"{case['family']} payload in {case['path']} drew {status}, so it may have reached an interpreter"
        found = leaks(body, cfg['leak_patterns'])
        if found:
            return f"{case['family']} payload in {case['path']} drew an error signature {found}"
        if seconds >= cfg['injection']['delay_seconds']:
            return f"{case['family']} payload in {case['path']} took {seconds:.1f} seconds, as long as its delay asks"
        return None
    raise ValueError(f'unknown case kind {k}')


def send(base, token, method, path, body=None):
    """One call, returning (status, body, seconds)."""
    data = json.dumps(body).encode() if body is not None else (b'{}' if method in ('POST', 'PUT') else None)
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    start = time.monotonic()
    try:
        with urllib.request.urlopen(urllib.request.Request(base + path, data=data, method=method, headers=headers), timeout=30) as r:
            return r.status, r.read().decode('utf-8', 'replace'), time.monotonic() - start
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace'), time.monotonic() - start


def execute(cases, call, cfg):
    """Run every case through call(identity, method, path, body), and judge each answer."""
    results = []
    for c in cases:
        if c['kind'] == 'rate':
            answers = [call(c['as'], c['method'], c['path'], None) for _ in range(c['count'])]
        elif c.get('parallel'):
            with concurrent.futures.ThreadPoolExecutor(c['parallel']) as ex:
                answers = list(ex.map(lambda _: call(c['as'], c['method'], c['path'], c.get('body')), range(c['parallel'])))
        else:
            answers = [call(c['as'], c['method'], c['path'], c.get('body'))]
        results.append(dict(c, statuses=[a[0] for a in answers], failure=evaluate(c, answers, cfg)))
    return results


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('api')
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    inv, cfg = load()
    try:
        cases = plan(a.api, inv, cfg)
    except ValueError as e:
        print(e)
        return 1
    t = next(e for e in cfg['apis'] if e['api'] == a.api)
    sys.path.insert(0, HERE)
    import stage_token
    tokens = {i: stage_token.token(v['client_id'], t['audience']) for i, v in t['identities'].items() if v.get('client_id')}
    results = execute(cases, lambda who, m, p, b: send(t['target'], tokens.get(who) if who else None, m, p, b), cfg)
    failed = sum(1 for r in results if r['failure'])
    for r in results:
        if r['failure']:
            print(f"FAIL    {r['kind']:9} {r['failure']}")
    json.dump({'api': a.api, 'cases': len(results), 'failed': failed, 'results': results}, open(a.out, 'w', encoding='utf-8'), indent=1)
    print(f'{a.api}: {len(results)} cases, {failed} failed')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
