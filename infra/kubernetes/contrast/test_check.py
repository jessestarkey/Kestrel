"""Prove infra/kubernetes/contrast/check.py refuses broken instrumentation. AP-3.2.2,
AP-5.9.1, and AP-5.9.2.

Each case breaks one copy of the register, the policy, or what the check reads beside
them, and expects the check to fail on the rule that covers it. The unchanged copies pass.
Run from the repository root: python infra/kubernetes/contrast/test_check.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402
import render  # noqa: E402

REG, POL, CTX = render.load('contrast.yaml'), render.load('protect-policy.yaml'), check.ctx()


def app(r, name):
    return next(a for a in r['applications'] if a['application'] == name)


def drop_reason(r, p, c):
    r['not_instrumented'].pop('service-desk')


def drop_stage(r, p, c):
    app(r, 'workbench').pop('stage')


def drop_prod(r, p, c):
    app(r, 'assistant').pop('prod')


def go_runtime(r, p, c):
    app(r, 'analyst-portal')['runtime'] = 'Zig'


def wrong_namespace(r, p, c):
    app(r, 'analyst-portal')['stage']['namespace'] = 'portal'


def pending_without_task(r, p, c):
    app(r, 'partner-api')['stage']['pending'] = 'add the namespace later'


def stage_protects(r, p, c):
    r['environments']['stage']['protect'] = True


def prod_assesses(r, p, c):
    r['environments']['prod']['assess'] = True


def undecided_failure(r, p, c):
    r['environments']['prod'].pop('failure_mode')


def stale_render(r, p, c):
    r['versions']['python'] = '9.0.0'


def cloud_server(r, p, c):
    r['server']['url'] = 'https://app.contrastsecurity.com/Contrast'


def no_rule(r, p, c):
    for rule in c['rulebase']['rules']:
        rule['services'] = [s for s in rule.get('services') or [] if s != 'kestrel-contrast-agent']


def no_flow(r, p, c):
    for a in c['flows']['spokes']['mt2-prod']['apps']:
        if a['name'] == 'partner-api':
            a['egress'] = [e for e in a['egress'] if e['to'] != 'dc-security-monitoring']


def baked_agent(r, p, c):
    c['images']['infra/images/app/Dockerfile'] = 'FROM python:3.12\nRUN pip install contrast-agent\n'


def no_treatment(r, p, c):
    p['classes'][0]['treatment'] = 'maybe'


def asp_mismatch(r, p, c):
    next(cl for cl in p['classes'] if cl['name'] == 'Cross-site scripting')['treatment'] = 'block'


def policy_missing_app(r, p, c):
    p['applications'].pop('partner-api')


def early_promotion(r, p, c):
    p['applications']['workbench'] = {'mode': 'blocking', 'since': '2029-01-10', 'monitor_began': '2029-01-01', 'approval': 'Kendra Voss'}


def promotion_without_approval(r, p, c):
    p['applications']['workbench'] = {'mode': 'blocking', 'since': '2029-03-10', 'monitor_began': '2029-01-01'}


def deviation_without_approval(r, p, c):
    p['deviations'] = [{'application': 'workbench', 'rule': 'xxe', 'treatment': 'monitor', 'reason': 'A vendor parser'}]


CASES = {
    'a target not instrumented without a reason': ('(1)', drop_reason),
    'a DAST target with no stage agent': ('(1)', drop_stage),
    'an edge application with no production agent': ('(2)', drop_prod),
    'a runtime neither injected nor a gap': ('(3)', go_runtime),
    'a namespace not in the flow map': ('(3)', wrong_namespace),
    'a pending entry with no task': ('(3)', pending_without_task),
    'a stage agent that protects': ('(4)', stage_protects),
    'a production agent that assesses': ('(4)', prod_assesses),
    'no decided failure mode': ('(4)', undecided_failure),
    'stale rendered resources': ('(4)', stale_render),
    "an agent pointed at Contrast's cloud": ('(5)', cloud_server),
    'no rule admitting the agents': ('(5)', no_rule),
    'a namespace with no path to the TeamServer': ('(5)', no_flow),
    'an agent baked into an image': ('(6)', baked_agent),
    'a class with no treatment': ('(7)', no_treatment),
    "a treatment the ASP's table does not state": ('(7)', asp_mismatch),
    'a production application missing from the policy': ('(7)', policy_missing_app),
    'blocking before 30 days in monitor mode': ('(7)', early_promotion),
    "blocking without the Security Team's approval": ('(7)', promotion_without_approval),
    'a deviation with no approval': ('(7)', deviation_without_approval),
}

failures = []
base = check.check(REG, POL, CTX)
if base:
    failures.append(f'the unchanged copies fail: {base}')
for name, (rule, breaker) in CASES.items():
    r, p, c = copy.deepcopy(REG), copy.deepcopy(POL), copy.deepcopy(CTX)
    breaker(r, p, c)
    errs = check.check(r, p, c)
    if not any(e.startswith(rule) for e in errs):
        failures.append(f'{name}: expected a {rule} failure, got {errs}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'infra/kubernetes/contrast/check.py passes the unchanged copies and refuses all {len(CASES)} broken copies')
