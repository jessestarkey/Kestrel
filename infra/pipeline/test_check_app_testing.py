"""Prove check_app_testing.py rejects broken DAST targets and API test entries.

Each case breaks one rule in a copy of the real files, and the check must find it. The
real files must pass.

Run from the repository root: python infra/pipeline/test_check_app_testing.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from check_app_testing import check, context  # noqa: E402

DAST = yaml.safe_load(open(os.path.join(HERE, 'dast.yaml'), encoding='utf-8'))
TESTS = yaml.safe_load(open(os.path.join(HERE, 'api-tests.yaml'), encoding='utf-8'))
CTX = context()


def target(d, app):
    return next(t for t in d['targets'] if t['application'] == app)


def api(t, name):
    return next(e for e in t['apis'] if e['api'] == name)


def seq(t, sid):
    return next(s for s in t['sequences'] if s['id'] == sid)


def drop_profile(d, app, pid):
    target(d, app)['profiles'] = [p for p in target(d, app)['profiles'] if p['id'] != pid]


def t_ctx(ctx, name, text):
    ctx['templates'][name] = text


CASES = {
    'an edge application with no target': ('dast', lambda d: d['targets'].remove(target(d, 'workbench'))),
    'a reason removed from not_scanned': ('dast', lambda d: d['not_scanned'].pop('confluence')),
    'a target scanned by another team\'s runner': ('dast', lambda d: target(d, 'workbench').update(runner='mt1')),
    'a target in production': ('dast', lambda d: target(d, 'analyst-portal').update(url='https://portal.mt1-prod.az.kestrel.mil')),
    'no unauthenticated scan': ('dast', lambda d: drop_profile(d, 'assistant', 'unauthenticated')),
    'a granted role with no profile': ('dast', lambda d: drop_profile(d, 'analyst-portal', 'mt1-analyst')),
    'a profile for a role nobody holds': ('dast', lambda d: target(d, 'workbench')['profiles'][1].update(role='mt9-analyst')),
    'a group that is not a bundle': ('dast', lambda d: target(d, 'assistant')['profiles'][1].update(group='everyone')),
    'a profile with no canary': ('dast', lambda d: target(d, 'workbench')['profiles'][1].pop('canary')),
    'a pending profile with no task': ('dast', lambda d: target(d, 'service-desk')['profiles'][1].update(pending='later')),
    'an active scan on every candidate': ('dast', lambda d: d['depths']['candidate'].update(full_scan=True)),
    'a passive release scan': ('dast', lambda d: d['depths']['release'].update(full_scan=False)),
    'an API scanned by testing that has no test entry': ('dast', lambda d: target(d, 'partner-api').update(api='partner-orders')),
    'a first-party API with no entry': ('tests', lambda t: t['not_tested'].pop('alert-triage-summaries')),
    'a test target through the edge': ('tests', lambda t: api(t, 'planning-agent-drafts').update(target='https://planning-agent.kestrel.mil')),
    'no denied identity': ('tests', lambda t: api(t, 'planning-agent-drafts')['identities']['mt2-analyst'].update(allowed=True)),
    'a shared limit, not per identity': ('tests', lambda t: api(t, 'planning-agent-drafts')['rate_limit'].update(scope='global')),
    'a fuzzing profile GitLab lacks': ('tests', lambda t: api(t, 'planning-agent-drafts').update(fuzzing_profile='Thorough')),
    'a GraphQL API with no introspection case': ('ctx', lambda c: next(a for a in c['apis'] if a['id'] == 'planning-agent-drafts').update(kind='graphql')),
    'an object route with no object case': ('tests', lambda t: api(t, 'analyst-assistant-questions').update(objects=[])),
    'an object case made by its owner': ('tests', lambda t: api(t, 'planning-agent-drafts')['objects'][0].update(**{'as': 'approval-queue'})),
    'a running entry with no audience': ('tests', lambda t: api(t, 'planning-agent-drafts').pop('audience')),
    'an abuse case the model lacks': ('tests', lambda t: seq(t, 'SEQ-003').update(abuse_case='ASVS V99.9: Invented')),
    'a sequence on an undeclared route': ('tests', lambda t: seq(t, 'SEQ-003')['steps'][0].update(request='DELETE /v1/questions/{questionId}')),
    'no replay step anywhere': ('tests', lambda t: [s.update(classes=[c for c in s['classes'] if c != 'replay'], steps=[x for x in s['steps'] if x.get('class') != 'replay']) for s in t['sequences']]),
    'a named workflow missing': ('tests', lambda t: t['sequences'].remove(seq(t, 'SEQ-002'))),
    'classes that differ from the steps': ('tests', lambda t: seq(t, 'SEQ-003').update(classes=['client-value'])),
    'DAST pulled from GitLab\'s registry': ('ctx', lambda c: t_ctx(c, 'dast.gitlab-ci.yml', c['templates']['dast.gitlab-ci.yml'].replace('artifactory.kestrel.mil/gitlab', 'registry.gitlab.com'))),
    'a token report users can download': ('ctx', lambda c: t_ctx(c, 'api-security.gitlab-ci.yml', c['templates']['api-security.gitlab-ci.yml'].replace('access: none', 'access: all'))),
    'no coverage step': ('ctx', lambda c: t_ctx(c, 'dast.gitlab-ci.yml', c['templates']['dast.gitlab-ci.yml'].replace('scripts/dast_coverage.py', 'scripts/other.py'))),
}

failed = []
base = check(DAST, TESTS, CTX)
if base:
    failed.append('the real files')
    print('the real files fail:\n  ' + '\n  '.join(base))
for name, (which, broken) in CASES.items():
    d, t, c = copy.deepcopy(DAST), copy.deepcopy(TESTS), copy.deepcopy(CTX)
    broken({'dast': d, 'tests': t, 'ctx': c}[which])
    if check(d, t, c):
        print(f'rejected: {name}')
    else:
        failed.append(name)
        print(f'ACCEPTED: {name}')
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'all {len(CASES)} broken copies rejected, and the real files pass')
