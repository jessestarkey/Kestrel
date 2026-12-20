"""Prove the DAST and API test scripts build the right scans and judge answers correctly.

Covers dast_profile.py, dast_coverage.py, api_profile.py, stage_token.py's request, and
api_tests.py, with a fake service in place of the network.

Run from the repository root: python infra/pipeline/scripts/test_app_testing_scripts.py
"""
import os, sys, urllib.parse
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import api_profile, api_tests, dast_coverage, dast_profile, stage_token  # noqa: E402

failed = []


def expect(name, ok):
    print(('ok      ' if ok else 'FAILED  ') + name)
    if not ok:
        failed.append(name)


def raises(fn):
    try:
        fn()
        return False
    except ValueError:
        return True


# dast_profile.py
reg = yaml.safe_load(open(os.path.join(INFRA, 'pipeline', 'dast.yaml'), encoding='utf-8'))
v = dast_profile.variables(reg, 'analyst-portal', 'mt1-analyst', 'release')
expect('a release scan runs active checks', v['DAST_FULL_SCAN'] == 'true')
expect('a scan sends headers to its own host alone', v['DAST_SCOPE_ALLOW_HOSTS'] == 'portal.mt1-stage.kestrel.mil')
expect('an authenticated scan carries its canary and identity', v['DAST_CANARY'] == '/products/drafts' and v['SCAN_AUDIENCE'].startswith('api://'))
v = dast_profile.variables(reg, 'analyst-portal', 'unauthenticated', 'candidate')
expect('a candidate scan is passive', v['DAST_FULL_SCAN'] == 'false' and 'SCAN_CLIENT_ID' not in v)
expect('sign-out paths are excluded', 'https://portal.mt1-stage.kestrel.mil/logout' in v['DAST_SCOPE_EXCLUDE_URLS'])
expect('a pending profile is refused', raises(lambda: dast_profile.variables(reg, 'service-desk', 'service-desk-customer', 'release')))
expect('an API-tested target is refused', raises(lambda: dast_profile.variables(reg, 'partner-api', 'unauthenticated', 'release')))
expect('an unknown depth is refused', raises(lambda: dast_profile.variables(reg, 'workbench', 'unauthenticated', 'nightly')))

# dast_coverage.py
res = lambda *paths: {'scan': {'scanned_resources': [{'method': 'GET', 'url': 'https://portal.mt1-stage.kestrel.mil' + p} for p in paths]}}
expect('a scan that reached its canary passes', dast_coverage.problems(res('/', '/products/drafts/7'), ['/signin-oidc'], '/products/drafts') == [])
expect('a scan that never reached its canary fails', len(dast_coverage.problems(res('/', '/help'), ['/signin-oidc'], '/products/drafts')) == 1)
expect('a scan sent back to sign in fails', len(dast_coverage.problems(res('/products/drafts', '/signin-oidc'), ['/signin-oidc'], '/products/drafts')) == 1)
expect('a report with no resources fails', len(dast_coverage.problems({'scan': {}}, ['/signin-oidc'], '/products/drafts')) == 1)
expect('a prefix that only looks like the canary does not count', len(dast_coverage.problems(res('/products/drafts-old'), [], '/products/drafts')) == 1)

# stage_token.py
body = urllib.parse.parse_qs(stage_token.request_body('cid', 'api://kestrel-x-stage', 'assertion').decode())
expect('the exchange asks for the stage audience with a client assertion',
       body['scope'] == ['api://kestrel-x-stage/.default'] and body['grant_type'] == ['client_credentials']
       and body['client_assertion_type'] == ['urn:ietf:params:oauth:client-assertion-type:jwt-bearer'])

# api_profile.py and api_tests.py
inv, cfg = api_tests.load()
v = api_profile.variables('analyst-assistant-questions', inv, cfg)
expect('fuzzing targets the service in stage and skips retired versions',
       v['FUZZAPI_TARGET_URL'] == 'https://assistant.mt1-stage.kestrel.mil' and v['FUZZAPI_EXCLUDE_PATHS'] == '/v0/*')
expect('a pending API is refused for fuzzing', raises(lambda: api_profile.variables('partner-products', inv, cfg)))
expect('a pending API is refused for tests', raises(lambda: api_tests.plan('partner-products', inv, cfg)))

cases = api_tests.plan('analyst-assistant-questions', inv, cfg)
kinds = {c['kind'] for c in cases}
expect('every kind of case is planned', kinds == {'contract', 'access', 'rate', 'injection', 'sequence'})
expect('every route is called anonymously',
       {(c['method'], c['path']) for c in cases if c['kind'] == 'access' and c['as'] is None}
       == {('POST', '/v1/questions'), ('GET', '/v1/questions/q-stage-0001'), ('GET', '/healthz')})
expect('the retired version is probed', any(c['kind'] == 'contract' and c['path'] == '/v0/' for c in cases))
expect('the object case runs as the identity that does not own it',
       any(c['kind'] == 'access' and c.get('note') and c['as'] == 'signals-analyst' for c in cases))


DECLARED = {('POST', '/v1/questions'), ('GET', '/v1/questions/q-stage-0001'), ('GET', '/healthz')}


def service(secure):
    """A fake assistant: secure refuses what it should, insecure serves everything."""
    def call(who, method, path, body):
        if not secure:
            return 200, 'Traceback (most recent call last)', 6.0
        if (method, path) not in DECLARED:
            return 404, '', 0.1
        if who is None:
            return 401, '', 0.1
        if who == 'signals-analyst':
            return 403, '', 0.1
        return 200, '{}', 0.1
    return call


class Limited:
    """Serves the allowed identity until its limit, then throttles it."""
    def __init__(self, inner, limit):
        self.inner, self.limit, self.n = inner, limit, 0

    def __call__(self, who, method, path, body):
        if who == 'imagery-analyst' and method == 'GET' and path == '/v1/questions/q-stage-0001':
            self.n += 1
            if self.n > self.limit:
                return 429, 'Too many requests', 0.1
        return self.inner(who, method, path, body)


rate = [c for c in cases if c['kind'] == 'rate']
good = api_tests.execute(cases, Limited(service(True), rate[0]['limit']), cfg)
expect('a service that refuses and throttles correctly passes', [r['failure'] for r in good if r['failure']] == [])
bad = api_tests.execute(cases, service(False), cfg)
failing = {r['kind'] for r in bad if r['failure']}
expect('a service that serves everything fails every kind', failing == {'contract', 'access', 'rate', 'injection', 'sequence'})
leaky = api_tests.evaluate(rate[0], [(200, '', 0.1)] * rate[0]['limit'] + [(429, 'at com.kestrel.Api(Api.java:12)', 0.1)] * 10, cfg)
expect('a throttled answer that leaks a stack frame fails', bool(leaky))
early = api_tests.evaluate(rate[0], [(429, '', 0.1)] * (rate[0]['limit'] + 10), cfg)
expect('throttling below the limit fails', bool(early))
inj = next(c for c in cases if c['kind'] == 'injection' and c['family'] == 'sql')
expect('a slow answer to a timing payload fails', bool(api_tests.evaluate(inj, [(200, '', 5.2)], cfg)))
expect('a quick refusal of a payload passes', api_tests.evaluate(inj, [(400, 'invalid', 0.1)], cfg) is None)
conc = {'kind': 'sequence', 'method': 'POST', 'path': '/x', 'parallel': 5, 'expect_successes': 1}
expect('two concurrent approvals of one draft fail', bool(api_tests.evaluate(conc, [(200, '', 0.1)] * 2 + [(409, '', 0.1)] * 3, cfg)))

# GraphQL schema cases, on a copy of an entry made GraphQL.
import copy  # noqa: E402
ginv, gcfg = copy.deepcopy(inv), copy.deepcopy(cfg)
gentry = next(a for a in ginv['apis'] if a['id'] == 'planning-agent-drafts')
gentry.update(kind='graphql', routes=['POST /graphql'])
gtest = next(a for a in gcfg['apis'] if a['api'] == 'planning-agent-drafts')
gtest.update(objects=[], schema_cases=['introspection', 'depth', 'batching', 'field-authorization'], field_query='{ draft(id: "d-stage-0001") { approver } }')
gcfg['sequences'] = []
gcases = {c['case']: c for c in api_tests.plan('planning-agent-drafts', ginv, gcfg) if c['kind'] == 'schema'}
expect('a GraphQL API gets each schema case, the field case as the denied identity',
       set(gcases) == {'introspection', 'depth', 'batching', 'field-authorization'} and gcases['field-authorization']['as'] == 'mt2-analyst')
expect('introspection that answers with the schema fails', bool(api_tests.evaluate(gcases['introspection'], [(200, '{"data": {"__schema": {}}}', 0.1)], cfg)))
expect('introspection refused with an error passes', api_tests.evaluate(gcases['introspection'], [(200, '{"errors": [{"message": "disabled"}]}', 0.1)], cfg) is None)
expect('a batch answered as a list fails', bool(api_tests.evaluate(gcases['batching'], [(200, '[{"data": {}}]', 0.1)], cfg)))
expect('a deep query served fails', bool(api_tests.evaluate(gcases['depth'], [(200, '{"data": {}}', 0.1)], cfg)))

if failed:
    sys.exit(f'{len(failed)} failed: {failed}')
print('the DAST and API test scripts build and judge every case as designed')
