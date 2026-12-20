"""Check KESTREL's DAST targets and API security tests. AP-3.2.1, AP-3.2.3, and AP-3.4.1 to
AP-3.4.4, under ASP Section 5.

The rules:
  (1) Every edge application in infra/network/waf.yaml has a DAST target, or a reason
      under not_scanned. Each target is an edge application, scanned in its team's stage
      by its team's runner, or names the API inventory entry API testing covers instead.
  (2) Each target scans unauthenticated, and once for every role the identity model
      grants on the application (infra/identity/non-privileged.yaml's custom roles), or
      for an entitlement bundle where the application reads a group. Each authenticated
      profile names its scan identity, a client ID, and a canary path, and a profile that
      waits names its task.
  (3) The candidate depth is passive on a bounded crawl, and the release and scheduled
      depths run active checks.
  (4) Every first-party API in the runtime API inventory has a test entry, or a reason
      under not_tested. Each entry names a stage target, an allowed and a denied
      identity, a per-identity limit, and a fuzzing profile GitLab offers. Every declared
      route that names an object has an object case, made as an identity that does not
      own the object. An entry that waits names its task. A GraphQL API's entry adds
      introspection, query depth, batching, and field authorization cases, and a gRPC
      API's adds a reflection case, since neither kind's routes show those surfaces.
  (5) Every abuse sequence traces to an abuse case in its application's threat model, or
      to the design. Together they cover skipped, reordered, replayed, concurrent, and
      client-supplied steps, and the three workflows the design names. A sequence that
      runs uses its API's declared routes and identities.
  (6) The DAST and API security templates pull their analyzers through Artifactory, keep
      each token's dotenv report from every user, and run the coverage and test scripts.

Run from the repository root: python infra/pipeline/check_app_testing.py
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PROFILES = {'Quick-10', 'Medium-20', 'Medium-50', 'Long-100'}
CLASSES = {'skip', 'reorder', 'replay', 'concurrent', 'client-value'}
WORKFLOWS = ['approval of agent drafts', 'partner release', 'payload vendor split']
SCHEMA_CASES = {'graphql': {'introspection', 'depth', 'batching', 'field-authorization'}, 'grpc': {'reflection'}}
GUID = re.compile(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')
RUNNER_TEAM = {'mt1': 'Mission Team 1', 'mt2': 'Mission Team 2', 'platform': 'Platform Team'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def context():
    return {
        'waf': y('infra', 'network', 'waf.yaml')['applications'],
        'roles': y('infra', 'identity', 'non-privileged.yaml'),
        'bundles': {b['id'] for b in y('infra', 'identity', 'entitlements.yaml')['bundles']},
        'apis': y('infra', 'inventory', 'apis.yaml')['apis'],
        'apps': y('infra', 'inventory', 'applications.yaml')['applications'],
        'models': y('threat-models', 'register.yaml')['models'] if 'models' in y('threat-models', 'register.yaml') else y('threat-models', 'register.yaml'),
        'templates': {n: open(os.path.join(HERE, 'templates', n), encoding='utf-8').read()
                      for n in ('dast.gitlab-ci.yml', 'api-security.gitlab-ci.yml')},
    }


def abuse_cases(models, tm):
    entries = models if isinstance(models, list) else next(v for v in models.values() if isinstance(v, list))
    m = next((e for e in entries if e.get('id') == tm), None)
    if not m or not m.get('model'):
        return None
    path = os.path.join(ROOT, 'threat-models', m['model'], '02-abuse-and-reqs.yml')
    return set((yaml.safe_load(open(path, encoding='utf-8')) or {}).get('abuse_cases') or {}) if os.path.exists(path) else None


def check(dast, tests, ctx):
    errors = []
    # (1) and (2) DAST targets.
    targets = {t['application']: t for t in dast['targets']}
    for app in sorted(set(ctx['waf']) - set(targets) - set(dast.get('not_scanned') or {})):
        errors.append(f'{app}: an edge application with no DAST target and no reason under not_scanned')
    custom = ctx['roles'].get('custom_roles') or []
    jira_roles = {r['role'] for r in ctx['roles']['platform_roles'].get('jira', [])}
    for app, t in targets.items():
        if app not in ctx['waf']:
            errors.append(f'{app}: not an edge application in waf.yaml')
        if t.get('scanned_by'):
            if t['scanned_by'] != 'api-security' or not any(a['id'] == t.get('api') for a in ctx['apis']) \
                    or not any(a['api'] == t.get('api') for a in tests['apis']):
                errors.append(f'{app}: scanned by API testing, so it must name an API in the inventory and in api-tests.yaml')
            continue
        team = RUNNER_TEAM.get(t.get('runner'))
        if team != t.get('team'):
            errors.append(f"{app}: the {t.get('runner')} runner does not run {t.get('team')}'s jobs")
        if not re.fullmatch(r'https://[a-z0-9-]+\.(mt1|mt2|plat|ml|data)-stage\.kestrel\.mil', t.get('url', '')):
            errors.append(f"{app}: the target must be its stage deployment, not {t.get('url')}")
        profiles = {p['id']: p for p in t['profiles']}
        if 'unauthenticated' not in profiles:
            errors.append(f'{app}: needs an unauthenticated scan')
        want = {r['id'] for r in custom if r['application'] == app}
        have = {p.get('role') for p in profiles.values() if p.get('role')}
        for r in sorted(want - have):
            errors.append(f'{app}: role {r} has no authenticated DAST profile')
        for pid, p in profiles.items():
            if pid == 'unauthenticated':
                continue
            if p.get('role') and p['role'] not in want | jira_roles:
                errors.append(f"{app} {pid}: role {p['role']} is not a role the identity model grants on it")
            if p.get('group') and p['group'] not in ctx['bundles']:
                errors.append(f"{app} {pid}: group {p['group']} is not an entitlement bundle")
            if not p.get('role') and not p.get('group'):
                errors.append(f'{app} {pid}: names neither the role nor the group it tests')
            if p.get('scan_identity') != f'kestrel-dast-{app}-{pid}' and p.get('scan_identity') != f'kestrel-dast-{pid}':
                errors.append(f'{app} {pid}: the scan identity must be named for the application and profile')
            if not GUID.match(str(p.get('client_id', ''))):
                errors.append(f'{app} {pid}: needs the scan identity client ID')
            if not str(p.get('canary', '')).startswith('/'):
                errors.append(f'{app} {pid}: needs a canary path only that role reaches')
            if 'pending' in p and not re.search(r'[A-Z]+-\d+', str(p['pending'])):
                errors.append(f'{app} {pid}: a pending profile names its task')
            if not p.get('pending') and not str(t.get('audience', '')).startswith('api://'):
                errors.append(f'{app}: an authenticated profile needs the stage audience')
    # (3) Depths.
    d = dast['depths']
    if d['candidate']['full_scan'] or not d['release']['full_scan'] or not d['scheduled']['full_scan']:
        errors.append('depths: candidates run passive checks, and release and scheduled scans run active ones')
    if d['candidate']['crawl_max_actions'] > d['scheduled']['crawl_max_actions']:
        errors.append('depths: the candidate crawl must be bounded below the scheduled crawl')
    # (4) API test entries.
    inv = {a['id']: a for a in ctx['apis']}
    first = {a['id'] for a in ctx['apis'] if ctx['apps'].get(a['application'], {}).get('origin', 'first-party') == 'first-party'}
    entries = {e['api']: e for e in tests['apis']}
    for api in sorted(first - set(entries) - set(tests.get('not_tested') or {})):
        errors.append(f'{api}: a first-party API with no test entry and no reason under not_tested')
    for api, reason in (tests.get('not_tested') or {}).items():
        if not re.search(r'[A-Z]+-\d+', str(reason)):
            errors.append(f'{api}: a reason under not_tested names the task that will add its tests')
    for api, e in entries.items():
        if api not in inv:
            errors.append(f'{api}: not in the runtime API inventory')
            continue
        if not str(e.get('target', '')).startswith('https://') or '-stage.' not in e['target']:
            errors.append(f'{api}: the target must be the service in stage')
        ids = e.get('identities') or {}
        if not any(v.get('allowed') for v in ids.values()) or all(v.get('allowed') for v in ids.values()):
            errors.append(f'{api}: needs an allowed and a denied identity')
        if not (e.get('rate_limit') or {}).get('per_minute') or e['rate_limit'].get('scope') != 'identity':
            errors.append(f'{api}: needs its per-identity limit')
        if e.get('fuzzing_profile') not in PROFILES:
            errors.append(f"{api}: {e.get('fuzzing_profile')} is not a GitLab API Fuzzing profile")
        if e.get('pending'):
            if not re.search(r'[A-Z]+-\d+', str(e['pending'])):
                errors.append(f'{api}: a pending entry names its task')
        else:
            if not str(e.get('audience', '')).startswith('api://') or not all(GUID.match(str(v.get('client_id', ''))) for v in ids.values()):
                errors.append(f'{api}: a running entry needs its stage audience and each identity\'s client ID')
        need = SCHEMA_CASES.get(inv[api].get('kind'), set())
        if need - set(e.get('schema_cases') or []):
            errors.append(f"{api}: a {inv[api]['kind']} API needs {sorted(need)} cases under schema_cases")
        routes = [r for r in inv[api]['routes'] if ' ' in r]
        objects = {o['route']: o for o in e.get('objects') or []}
        for r in routes:
            if re.search(r'\{\w+\}', r) and r not in objects:
                errors.append(f'{api}: {r} names an object, so it needs an object case')
        for r, o in objects.items():
            if r not in routes:
                errors.append(f'{api}: {r} is not a declared route')
            if o.get('as') == o.get('owner') or o.get('as') not in ids or o.get('owner') not in ids:
                errors.append(f'{api}: the object case on {r} is made by an identity that does not own the object')
            if set(re.findall(r'\{(\w+)\}', r)) - set(o.get('fixture') or {}):
                errors.append(f'{api}: the object case on {r} needs a fixture for every parameter')
    # (5) Sequences.
    seqs = tests.get('sequences') or []
    if len({s['id'] for s in seqs}) != len(seqs):
        errors.append('sequences: two share an ID')
    covered = set()
    for s in seqs:
        covered |= set(s.get('classes') or [])
        if s.get('threat_model'):
            cases = abuse_cases(ctx['models'], s['threat_model'])
            if cases is None or s.get('abuse_case') not in cases:
                errors.append(f"{s['id']}: {s.get('abuse_case')} is not an abuse case in {s['threat_model']}'s model")
        elif s.get('design') != 'AP-3.4':
            errors.append(f"{s['id']}: traces to no threat model abuse case or design workflow")
        steps = {st.get('class') for st in s['steps']} - {None}
        if steps != set(s.get('classes') or []):
            errors.append(f"{s['id']}: its classes must be the classes its steps exercise")
        if s.get('pending'):
            if not re.search(r'[A-Z]+-\d+', str(s['pending'])):
                errors.append(f"{s['id']}: a pending sequence names its task")
            continue
        e = entries.get(s['api'])
        if not e or e.get('pending'):
            errors.append(f"{s['id']}: runs against {s['api']}, which has no running test entry")
            continue
        for st in s['steps']:
            if st['request'] not in inv[s['api']]['routes']:
                errors.append(f"{s['id']}: {st['request']} is not a declared route of {s['api']}")
            if st['as'] not in e['identities']:
                errors.append(f"{s['id']}: {st['as']} is not one of {s['api']}'s identities")
    for c in sorted(CLASSES - covered):
        errors.append(f'sequences: no sequence exercises {c} steps')
    for w in WORKFLOWS:
        if not any(w in s.get('workflow', '') for s in seqs):
            errors.append(f'sequences: the design names the {w} workflow, and no sequence covers it')
    # (6) Templates.
    for name, need in [('dast.gitlab-ci.yml', ['template: Security/DAST.gitlab-ci.yml', 'SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/',
                                               'access: none', 'scripts/dast_profile.py', 'scripts/dast_coverage.py', 'scripts/stage_token.py']),
                       ('api-security.gitlab-ci.yml', ['template: Security/API-Fuzzing.gitlab-ci.yml', 'SECURE_ANALYZERS_PREFIX: artifactory.kestrel.mil/',
                                                       'access: none', 'scripts/api_profile.py', 'scripts/api_tests.py', 'scripts/stage_token.py'])]:
        for n in need:
            if n not in ctx['templates'][name]:
                errors.append(f'{name}: must contain {n}')
    return errors


def main():
    dast = yaml.safe_load(open(os.path.join(HERE, 'dast.yaml'), encoding='utf-8'))
    tests = yaml.safe_load(open(os.path.join(HERE, 'api-tests.yaml'), encoding='utf-8'))
    errors = check(dast, tests, context())
    if errors:
        print('\n'.join(errors))
        return 1
    running = [e['api'] for e in tests['apis'] if not e.get('pending')]
    print(f"{len(dast['targets'])} DAST targets, each unauthenticated and per role, and {len(tests['apis'])} tested APIs, "
          f"{len(running)} running now, with {len(tests['sequences'])} abuse sequences")
    return 0


if __name__ == '__main__':
    sys.exit(main())
