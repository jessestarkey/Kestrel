"""Prove check_ai_gateway.py rejects a broken AI gateway. AI-8.2.1, AI-8.2.2, AI-8.5.1, AI-8.5.2, and AI-8.1.2.

Each case edits a copy of ai-gateway.yaml, or of the root's tfvars and policies, and
expects the check to fail on the rule that covers it. The real register passes, and so
does a well-formed durable block.
Run from the repository root: python infra/network/test_check_ai_gateway.py
"""
import copy, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_ai_gateway.py')
GW = os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway')
BASE = yaml.safe_load(open(os.path.join(HERE, 'ai-gateway.yaml'), encoding='utf-8'))
BLOCK = {'principal': 'report-index', 'reason': 'Retried against its limit for two days', 'by': 'Priya Raman', 'date': '2000-01-01', 'ticket': 'SEC-9999'}


def caller(r, p):
    return next(c for c in r['callers'] if c['principal'] == p)


REG = {
    'a model API without the ai- prefix': (lambda r: r['apis'].update({'chat': r['apis'].pop('ai-foundation-chat')}), '(1)'),
    'a generative API on an ungoverned model': (lambda r: r['apis']['ai-foundation-chat'].update(catalog_id='some-other-model'), '(1)'),
    'a use case left with no caller': (lambda r: r.update(callers=[c for c in r['callers'] if c['application'] != 'alert-triage']), '(1)'),
    'a caller with no inventory record': (lambda r: caller(r, 'report-index').update(application='report-index'), '(2)'),
    'a principal admitted twice': (lambda r: r['callers'].append(copy.deepcopy(caller(r, 'coding-agent'))), '(2)'),
    'an undefined class': (lambda r: caller(r, 'alert-triage').update(**{'class': 'unlimited'}), '(2)'),
    'a class with no daily total': (lambda r: r['classes']['automation']['per_workload'].pop('tokens_per_day'), '(3)'),
    'a class that serves people with no per-user limit': (lambda r: r['classes']['interactive'].pop('per_user'), '(3)'),
    'a per-user limit above the workload limit': (lambda r: r['classes']['agent']['per_user'].update(tokens_per_minute=90000), '(3)'),
    'one principal taking half the capacity': (lambda r: r['classes']['agent']['per_workload'].update(tokens_per_minute=200000), '(4)'),
    'a block shorter than its window': (lambda r: r['blocking']['automatic'].update(block_seconds=60), '(5)'),
    'no reinstatement path': (lambda r: r['blocking'].pop('reinstatement'), '(5)'),
    'a block with no ticket': (lambda r: r['blocking'].update(blocked=[{k: v for k, v in BLOCK.items() if k != 'ticket'}]), '(5)'),
    'a block of an unknown principal': (lambda r: r['blocking'].update(blocked=[dict(BLOCK, principal='stranger')]), '(5)'),
    'a block dated after the clock': (lambda r: r['blocking'].update(blocked=[dict(BLOCK, date='2099-01-01')]), '(5)'),
    'an API with no schema': (lambda r: r['apis']['ai-embedding']['input'].update(schema='missing.json'), '(7)'),
    'an API admitting form posts': (lambda r: r['apis']['ai-embedding']['input'].update(content_types=['application/json', 'multipart/form-data']), '(7)'),
    'a body limit beyond what validate-content checks': (lambda r: r['apis']['ai-detection-inference']['input'].update(max_body_bytes=8388608), '(7)'),
    'a generative API with no text bound': (lambda r: r['apis']['ai-foundation-chat']['input'].pop('max_prompt_chars'), '(7)'),
    'an output ceiling the schema does not enforce': (lambda r: r['apis']['ai-foundation-chat']['input'].update(max_output_tokens=2048), '(7)'),
    'a detection API with no image contract': (lambda r: r['apis']['ai-detection-inference']['input'].pop('contract'), '(7)'),
    'compressed bodies admitted': (lambda r: r['input_rules'].update(encoding='gzip'), '(7)'),
    'extraction scoring on a vendor model': (lambda r: r['extraction'].update(apis=['ai-foundation-chat']), '(8)'),
    'no lifetime budget': (lambda r: r['extraction'].update(lifetime_calls={}), '(8)'),
    'thresholds out of order': (lambda r: r['extraction'].update(throttle_at=80), '(8)'),
    'a suspension shorter than its window': (lambda r: r['extraction'].update(suspend_seconds=60), '(8)'),
    'a header the transformer never sets': (lambda r: r['extraction']['headers'].update(boundary='X-Kestrel-Edge'), '(8)'),
    'a caller choosing its own detail': (lambda r: r['extraction'].update(default_detail='raw'), '(8)'),
}
# Edits to the root's files: (file, old, new).
ROOTS = {
    'an application ID the register does not admit': ('kestrel.auto.tfvars', '  detection-ingest = ', '  stranger         = "x"\n  detection-ingest = '),
    'a limit counted by address': ('policies/model.xml.tftpl', 'counter-key="@(&quot;${api}-calls-&quot; + (string)context.Variables[&quot;caller&quot;])"', 'counter-key="@(context.Request.IpAddress)"'),
    'a schema left open': ('schemas/ai-embedding.json', '"additionalProperties": false,', '"additionalProperties": true,', '(7)'),
    'a policy that only logs schema failures': ('policies/model.xml.tftpl', 'size-exceeded-action="prevent"', 'size-exceeded-action="detect"', '(7)'),
    'a lifetime budget that renews daily': ('policies/model.xml.tftpl', 'renewal-period="0"', 'renewal-period="86400"', '(8)'),
}
PASSES = {'a well-formed durable block': lambda r: r['blocking'].update(blocked=[BLOCK])}


def run(reg, root_edit=None):
    d = tempfile.mkdtemp()
    try:
        p = os.path.join(d, 'ai-gateway.yaml')
        yaml.safe_dump(reg, open(p, 'w', encoding='utf-8'), sort_keys=False)
        env = dict(os.environ)
        if root_edit:
            gw = os.path.join(d, 'root')
            shutil.copytree(GW, gw, ignore=shutil.ignore_patterns('.terraform*'))
            f = os.path.join(gw, root_edit[0])
            t = open(f, encoding='utf-8').read()
            assert t.count(root_edit[1]) == 1, f'the case no longer matches {root_edit[0]}'
            open(f, 'w', encoding='utf-8').write(t.replace(root_edit[1], root_edit[2]))
            env['AI_GATEWAY_ROOT'] = gw
        return subprocess.run([sys.executable, CHECK, p], capture_output=True, text=True, cwd=ROOT, env=env)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run(BASE)
if r.returncode:
    failures.append(f'the real register fails: {r.stdout}')
for name, edit in PASSES.items():
    reg = copy.deepcopy(BASE)
    edit(reg)
    r = run(reg)
    if r.returncode:
        failures.append(f'{name}: expected a pass, got {r.stdout}')
for name, (edit, rule) in REG.items():
    reg = copy.deepcopy(BASE)
    edit(reg)
    r = run(reg)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
for name, edit in ROOTS.items():
    rule = edit[3] if len(edit) > 3 else '(6)'
    r = run(BASE, edit[:3])
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check_ai_gateway.py passes the real register and {len(PASSES)} good copy, and refuses all {len(REG) + len(ROOTS)} broken copies')
