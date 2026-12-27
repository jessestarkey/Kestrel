"""Prove check.py rejects broken agent action contracts. AI-8.7.1 to AI-8.7.4.

Each case edits a copy of the files the check reads and expects the check to fail on the
rule that covers it. The real files pass.
Run from the repository root: python infra/agent-tools/test_check.py
"""
import os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['infra/agent-tools/contracts.yaml', 'infra/agent-tools/check.py', 'infra/agent-tools/gateway.py', 'infra/agent-tools/catalog.py',
         'infra/agent-tools/session_guard.py', 'infra/agent-tools/route_check.py',
         'infra/agent-tools/executor.py', 'infra/agent-tools/render.py', 'infra/policy/agent-tools/data.json',
         'infra/policy/coding-agent/sandbox.rego', 'infra/network/flows.yaml', 'infra/crypto/keys/cmk-register.yaml',
         'infra/landing-zone/agent-tools/main.tf', 'infra/logging/coverage.yaml']
CONTRACTS = 'infra/agent-tools/contracts.yaml'


def contracts(edit):
    def apply(d):
        f = os.path.join(d, CONTRACTS)
        c = yaml.safe_load(open(f, encoding='utf-8'))
        edit(c)
        yaml.safe_dump(c, open(f, 'w', encoding='utf-8'), sort_keys=False)
        # Re-render the data, so each case breaks only the rule it names.
        subprocess.run([sys.executable, os.path.join(d, 'infra', 'agent-tools', 'render.py')], capture_output=True, cwd=d)
    return apply


def text(path, old, new):
    def apply(d):
        f = os.path.join(d, path)
        t = open(f, encoding='utf-8').read()
        assert old in t, f'the case no longer matches {path}'
        open(f, 'w', encoding='utf-8').write(t.replace(old, new, 1))
    return apply


CASES = {
    'a task authorizing an undefined action': (contracts(lambda c: c['tasks']['draft-flight-plan']['actions'].append('delete_draft')), '(1)'),
    'an action on an undefined tool': (contracts(lambda c: c['actions']['get_report'].update(tool='shell')), '(1)'),
    'a parameter of no known type': (contracts(lambda c: c['actions']['get_report']['params']['report_id'].update(type='any')), '(1)'),
    'an unbounded text parameter': (contracts(lambda c: c['actions']['search_reports']['params']['query'].pop('max_length')), '(1)'),
    'an unanchored identifier pattern': (contracts(lambda c: c['actions']['get_report']['params']['report_id'].update(pattern='RPT-[0-9]+')), '(1)'),
    'a safe default the schema refuses': (contracts(lambda c: c['actions']['search_reports'].update(safe_default={'results': [], 'note': 'x'})), '(1)'),
    'stale policy data': (text('infra/policy/agent-tools/data.json', '"max_results"', '"max_rows"'), '(2)'),
    'two tools sharing an identity': (contracts(lambda c: c['tools']['request-reader'].update(identity='id-mt2-tool-report-reader')), '(3)'),
    'a tool reaching the internet': (contracts(lambda c: c['tools']['report-reader'].update(destinations=['private-endpoints', 'internet'])), '(3)'),
    'a tool with a long time limit': (contracts(lambda c: c['tools']['draft-writer'].update(timeout_seconds=600)), '(3)'),
    'tool groups with no key': (text('infra/crypto/keys/cmk-register.yaml', 'consumers: [aci-agent-tools]', 'consumers: []'), '(3)'),
    'tool responses trusted': (contracts(lambda c: c['provenance'].update(trusted=['operator-request', 'tool-response'])), '(4)'),
    'a traced run of two words': (contracts(lambda c: c['provenance'].update(traced_run_words=2)), '(4)'),
    'a long-lived approval': (contracts(lambda c: c['integrity'].update(valid_seconds=3600)), '(5)'),
    'a binding that omits the parameters': (contracts(lambda c: c['integrity'].update(bound_fields=['session', 'action', 'tool', 'nonce', 'expires', 'delegation'])), '(5)'),
    'a tool identity that signs': (contracts(lambda c: c['integrity'].update(signer='id-mt2-tool-draft-writer')), '(5)'),
    'an agent with no mediation paths': (contracts(lambda c: c.update(paths=[x for x in c['paths'] if x['agent'] != 'coding-agent'])), '(6)'),
    'a coding agent policy that misses a lone ampersand': (text('infra/policy/coding-agent/sandbox.rego', '|&|', '|'), '(6)'),
    'no route check on flight plans': (contracts(lambda c: c['route_check'].update(applies_to=[])), '(7)'),
    'a route check on a kind no task submits': (contracts(lambda c: c['route_check'].update(applies_to=['flight-plan', 'strike-plan'])), '(7)'),
    'a route check reading no parameter': (contracts(lambda c: c['route_check'].update(param='waypoints')), '(7)'),
    'a no-fly kind the check treats as neither': (contracts(lambda c: c['route_check'].update(restrictive_kinds=['restricted-airspace'])), '(7)'),
    'a no-fly kind the check treats as operating': (contracts(lambda c: c['route_check'].update(operating_kinds=['operating-area', 'no-fly'])), '(7)'),
    'a gateway that skips the route check': (text('infra/agent-tools/gateway.py', 'route_check.check(', 'route_check.parse('), '(7)'),
}


def run(edit=None):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        if edit:
            edit(d)
        return subprocess.run([sys.executable, os.path.join(d, 'infra', 'agent-tools', 'check.py'), d], capture_output=True, text=True, cwd=d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run()
if r.returncode:
    failures.append(f'the real contracts fail: {r.stdout}{r.stderr}')
for name, (edit, rule) in CASES.items():
    r = run(edit)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check.py passes the real contracts and refuses all {len(CASES)} broken copies')
