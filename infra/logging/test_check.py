"""Prove the shared logging library and the logging check do what ASP Section 3 says.

The first part drives kestrel_log.py with a list sink and checks the records it builds,
redacts, refuses, and replaces. The second writes broken copies of the schema, the
coverage register, and the files they are held to into a copy of the repository, and
expects check.py to refuse each.
Run from the repository root: python infra/logging/test_check.py
"""
import os, re, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import kestrel_log

checks = []
TID = 'a' * 32
sent = []
prod = kestrel_log.Logger('analyst-portal', release='1.4.0', env='prod', sink=sent.append, host='portal-7f9c')
test = kestrel_log.Logger('analyst-portal', release='1.4.0', env='test', sink=sent.append, host='portal-7f9c')

r = prod.web('access-decision', 'success', user='analyst1@kestrel.mil', src='10.20.16.10', trace_id=TID, route='GET /reports/{id}', object='RPT-9')
checks += [
    ('a web record carries every required field', all(r.get(f) not in (None, '') for f in kestrel_log.SCHEMA['required'])),
    ('the time is UTC with milliseconds, as the parser reads it', re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}\+0000', r['time']) is not None),
    ('the record is sent', sent[-1] is r),
]
r = prod.security('authorization-denial', user='analyst1@kestrel.mil', src='10.20.16.10', trace_id=TID, reason='role lacks release', token='eyJ')
checks += [
    ('a forbidden field is dropped and named', 'token' not in r and r.get('redacted') == ['token']),
    ('a security event defaults to denied', r['result'] == 'denied' and r['class'] == 'security'),
]
try:
    test.web('access-decision', 'success', user='u', src='s', trace_id=TID)
    checks.append(('a record missing its class field fails in test', False))
except kestrel_log.SchemaError:
    checks.append(('a record missing its class field fails in test', True))
try:
    test.security('made-up', user='u', src='s', trace_id=TID, reason='x')
    checks.append(('an action outside the catalog fails in test', False))
except kestrel_log.SchemaError:
    checks.append(('an action outside the catalog fails in test', True))
r = prod.web('access-decision', 'success', user='u', src='s', trace_id='not-a-trace', route='GET /')
checks += [
    ('in prod a bad record becomes a schema violation', r['action'] == 'schema-violation' and r['class'] == 'security' and 'trace_id' in r['reason']),
    ('the violation still has a valid trace ID', re.fullmatch(r'[0-9a-f]{32}', r['trace_id']) is not None),
]
r = prod.workflow('approved', workflow='product-release', step='review', object='RPT-9', initiator='analyst2@kestrel.mil',
                  user='reviewer@kestrel.mil', src='10.20.16.10', trace_id=TID)
checks.append(('a workflow step carries its initiator and object', r['initiator'] == 'analyst2@kestrel.mil' and r['object'] == 'RPT-9'))


@prod.invocation(trigger='queue', identity='00000000-0000-0000-0000-000000000901')
def handle(message, *, src, trace_id):
    if message == 'bad':
        raise ValueError(message)
    return 'done'


checks.append(('a function returns its value', handle('ok', src='feedback-queue', trace_id=TID) == 'done'))
r = sent[-1]
checks.append(('an invocation records trigger, identity, source, and duration',
               r['action'] == 'function-invocation' and r['trigger'] == 'queue' and r['src'] == 'feedback-queue' and r['duration_ms'] >= 0 and r['result'] == 'success'))
try:
    handle('bad', src='feedback-queue', trace_id=TID)
except ValueError:
    pass
checks.append(('a failed invocation is recorded as an error', sent[-1]['result'] == 'error'))

r = prod.agent('tool-call', 'denied', tool='git', parameters={'command': 'git push --force', 'token': 'x'}, plan_step='3',
              approval='none', delegation=['dev1@kestrel.mil', 'coding-agent'], policy_decision='deny', policy_reason='force push',
              disposition='blocked', agent_session='s-1', user='dev1@kestrel.mil', src='sandbox', trace_id=TID)
checks += [
    ('a blocked tool call is recorded with its policy decision', r['class'] == 'agent' and r['disposition'] == 'blocked' and r['policy_reason'] == 'force push'),
    ('a credential in tool parameters is dropped', 'token' not in r['parameters'] and r.get('redacted') == ['parameters.token']),
]
try:
    test.agent('tool-call', 'success', tool='git', parameters={}, plan_step='1', approval='none', delegation=['u'], policy_decision='allow',
               policy_reason='allowed', disposition='dispatched', agent_session='s-1', user='u', src='sandbox', trace_id=TID)
    checks.append(('a dispatched call with no result fails in test', False))
except kestrel_log.SchemaError:
    checks.append(('a dispatched call with no result fails in test', True))
try:
    test.agent('session-end', 'success', delegation=['u'], agent_session='s-1', user='u', src='sandbox', trace_id=TID)
    checks.append(('a session end with no termination reason fails in test', False))
except kestrel_log.SchemaError:
    checks.append(('a session end with no termination reason fails in test', True))

# The check, against broken copies.
FILES = ['infra/logging/check.py', 'infra/logging/schema.yaml', 'infra/logging/coverage.yaml', 'infra/logging/kestrel_log.py',
         'infra/kubernetes/runtime-baseline/probe.py', 'infra/splunk/sources.yaml', 'infra/splunk/render.py',
         'infra/inventory/applications.yaml', 'infra/landing-zone/edge/kestrel.auto.tfvars', 'infra/landing-zone/edge/api-management.tf',
         'infra/landing-zone/edge/policies/global.xml.tftpl', 'infra/network/api-protection.yaml',
         'infra/policy/azure/initiatives/kestrel-resource-logging.json', 'infra/policy/azure/definitions/kestrel-log-function-apps.json',
         'infra/policy/azure/log-tables.yaml', 'tools/github/wiki/Application-Security-Plan.md', 'infra/network/ai-gateway.yaml',
         'infra/landing-zone/ai-gateway/main.tf', 'infra/landing-zone/ai-gateway/policies/global.xml.tftpl', 'tools/ai/use-cases.yaml']
COV, SCH = 'infra/logging/coverage.yaml', 'infra/logging/schema.yaml'


def run(edits):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        for f, old, new in edits:
            p = os.path.join(d, f)
            t = open(p, encoding='utf-8').read()
            assert t.count(old) >= 1, f'the case no longer matches {f}: {old!r}'
            open(p, 'w', encoding='utf-8').write(t.replace(old, new))
        return subprocess.run([sys.executable, os.path.join(d, FILES[0]), d], capture_output=True, text=True)
    finally:
        shutil.rmtree(d, ignore_errors=True)


good = run([])
checks.append(('the check accepts the repository', good.returncode == 0))
if good.returncode:
    print(good.stdout)
CASES = {
    'a schema without the acting user': [(SCH, '  user: The acting principal', '  actor: The acting principal')],
    'a probe action dropped from the catalog': [(SCH, 'state-change, export]', 'state-change]')],
    'a class field the schema does not define': [(SCH, 'web: [route]', 'web: [path]')],
    'a sourcetype Splunk does not parse': [(SCH, 'sourcetype: kestrel:app', 'sourcetype: kestrel:application')],
    'a library that carries its own schema': [('infra/logging/kestrel_log.py', "'schema.yaml'", "'schema-copy.yaml'")],
    'a first-party application with no entry': [(COV, '  coding-agent:\n    owner: Platform\n    inventory: coding-agent\n', '  coding-agent:\n    owner: Platform\n')],
    'an edge application without security events': [(COV, '  workbench:\n    owner: Mission Team 2\n    edge: workbench\n    classes: [web, security]',
                                                     '  workbench:\n    owner: Mission Team 2\n    edge: workbench\n    classes: [web]')],
    'no web events without a reason': [(COV, '    no_interface: A model behind', '    note: A model behind')],
    'a workflow with no approval step': [(COV, 'steps: [initiated, modified, approved, rejected, completed, cancelled]', 'steps: [initiated, modified, completed]')],
    'a workflow for an application without workflow events': [(COV, '    application: analyst-portal\n', '    application: workbench\n')],
    'a sampled gateway diagnostic': [('infra/landing-zone/edge/api-management.tf', 'sampling_percentage      = 100', 'sampling_percentage      = 10')],
    'no caller trace in the gateway policy': [('infra/landing-zone/edge/policies/global.xml.tftpl', 'name="partner-nation"', 'name="caller"')],
    'a trace below the diagnostic verbosity': [('infra/landing-zone/edge/policies/global.xml.tftpl', 'source="kestrel-gateway" severity="information"', 'source="kestrel-gateway" severity="verbose"')],
    'function apps outside the logging initiative': [('infra/policy/azure/initiatives/kestrel-resource-logging.json', '"policyDefinitionName": "kestrel-log-function-apps"', '"policyDefinitionName": "kestrel-log-cosmosdb"')],
    'an agent record without its delegation chain': [(SCH, '  agent: [agent_session, delegation]', '  agent: [agent_session]')],
    'an agent that writes no agent records': [(COV, '    classes: [web, security, workflow, agent]', '    classes: [web, security, workflow]')],
    'the AI gateway left out of the gateway list': [(COV, '  apim-kestrel-ai:\n', '  apim-kestrel-other:\n')],
    'no caller trace in the AI gateway policy': [('infra/landing-zone/ai-gateway/policies/global.xml.tftpl', 'name="caller"', 'name="who"')],
    'the ASP not naming the schema': [('tools/github/wiki/Application-Security-Plan.md', 'infra/logging/schema.yaml', 'the schema')],
}
for name, edits in CASES.items():
    r = run(edits)
    checks.append((f'refuses {name}', r.returncode != 0))

failed = [n for n, ok in checks if not ok]
for n, ok in checks:
    print(f"{'ok' if ok else 'FAILED'}: {n}")
if failed:
    sys.exit(f'{len(failed)} checks failed')
print(f'{len(checks)} checks of the logging library and the logging check hold')
