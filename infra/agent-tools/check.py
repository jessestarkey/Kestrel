"""Check the agents' action contracts, tool sandboxes, and mediation paths. AI-8.7.1 to
AI-8.7.4, under AISP Section 2.

The rules:
  (1) Every task names only defined actions and the kinds it may submit. Every action
      names a defined tool, closed parameters of a known type with their bounds, a
      closed response schema, and a safe default that matches that schema.
  (2) The policy's data.json is what render.py writes from this file.
  (3) Every tool class has its own identity, reaches only destinations the agent-tools
      subnet's flows allow, and stays within one CPU, one gigabyte, 64 megabytes of
      scratch, and a minute. The CMK register keys the tool container groups in Mission
      Team 2 Prod, and the root builds one group per class.
  (4) Tool responses and retrieved reports are untrusted, the traced run is between 4
      and 12 words, and instruction markers are listed.
  (5) Requests are signed with a P-384 key that only the gateway's identity uses, with a
      nonce of at least 16 bytes and a life of at most five minutes, over exactly the
      fields the executor verifies.
  (6) Every agent the logging register says can act has mediation paths listed, each
      with what mediates it. The planning agent's records come from the gateway, and the
      coding agent's sandbox policy splits commands at a lone ampersand and a newline.
  (7) The route check names only kinds a task submits, flight plans among them, and reads
      a text parameter of submit_draft. Its operating and restrictive kinds split every
      kind an approved area response can carry, and the gateway runs it. ACC-2029-001.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/agent-tools/check.py [root]
"""
import os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'agent-tools'))
import executor, gateway, render  # noqa: E402

p = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
load = lambda *a: yaml.safe_load(open(p(*a), encoding='utf-8'))  # noqa: E731
c = load('infra', 'agent-tools', 'contracts.yaml')
errors = []
KINDS = {'text': {'max_length'}, 'id': {'pattern'}, 'integer': {'min', 'max'}, 'enum': {'values'},
         'id-list': {'pattern', 'max_items'}, 'list': {'max_items', 'items'}}

# (1)
tasks, actions, tools = c.get('tasks') or {}, c.get('actions') or {}, c.get('tools') or {}
for name, t in tasks.items():
    for a in t.get('actions') or []:
        if a not in actions:
            errors.append(f'(1) {name}: authorizes {a}, which has no contract')
    if 'submit_draft' in (t.get('actions') or []) and not t.get('submit_kinds'):
        errors.append(f'(1) {name}: submits drafts but names no kind')


def fields_ok(where, spec, response):
    for k, s in (spec or {}).items():
        need = KINDS.get((s or {}).get('type'))
        if need is None or (response and s['type'] == 'id-list') or (not response and s['type'] == 'list'):
            errors.append(f'(1) {where}.{k}: type {(s or {}).get("type")} is not one the contracts define here')
        elif not need <= set(s):
            errors.append(f'(1) {where}.{k}: a {s["type"]} needs {", ".join(sorted(need - set(s)))}')
        elif s['type'] in ('id', 'id-list') and not (s['pattern'].startswith('^') and s['pattern'].endswith('$')):
            errors.append(f'(1) {where}.{k}: an identifier pattern is anchored at both ends')
        elif s['type'] == 'list':
            fields_ok(f'{where}.{k}', s['items'], True)


for name, a in actions.items():
    if a.get('tool') not in tools:
        errors.append(f'(1) {name}: runs on {a.get("tool")}, which is not a tool class')
    if not a.get('params') or not any(v.get('required') for v in a['params'].values()):
        errors.append(f'(1) {name}: names no required parameter')
    fields_ok(name, a.get('params'), False)
    fields_ok(f'{name} response', a.get('response'), True)
    if not a.get('response') or not gateway.conforms(a['response'], a.get('safe_default')):
        errors.append(f'(1) {name}: its safe default does not match its response schema')

# (2)
data = p('infra', 'policy', 'agent-tools', 'data.json')
if not os.path.exists(data) or open(data, encoding='utf-8').read().replace('\r\n', '\n') != render.text(c):
    errors.append('(2) data.json differs from contracts.yaml, so the policy decides on stale contracts')

# (3)
flows = load('infra', 'network', 'flows.yaml')
internal = flows['spokes']['mt2-prod'].get('internal') or []
reach = {to for f in internal if 'agent-tools' in f.get('from', []) for to in [f.get('to')]}
ids = [t.get('identity') for t in tools.values()]
for name, t in tools.items():
    if ids.count(t.get('identity')) > 1 or not str(t.get('identity', '')).startswith('id-mt2-tool-'):
        errors.append(f'(3) {name}: needs its own id-mt2-tool- identity')
    if not t.get('destinations') or set(t['destinations']) - reach:
        errors.append(f'(3) {name}: reaches {t.get("destinations")}, but the agent-tools subnet reaches only {sorted(reach)}')
    if not (0 < t.get('cpu', 0) <= 1 and 0 < t.get('memory_gb', 0) <= 1 and 0 < t.get('scratch_mb', 0) <= 64 and 0 < t.get('timeout_seconds', 0) <= 60 and t.get('max_response_bytes', 0) > 0):
        errors.append(f'(3) {name}: its limits exceed one CPU, one gigabyte, 64 megabytes, or a minute, or set no response size')
cmk = load('infra', 'crypto', 'keys', 'cmk-register.yaml')['keys']
if not any(k['spoke'] == 'mt2-prod' and 'aci-agent-tools' in (k.get('consumers') or []) for k in cmk):
    errors.append('(3) no Mission Team 2 Prod key in the CMK register protects the tool container groups')
root = open(p('infra', 'landing-zone', 'agent-tools', 'main.tf'), encoding='utf-8').read()
if 'for_each                            = local.tools' not in root or 'ip_address_type                     = "Private"' not in root:
    errors.append('(3) the agent-tools root does not build one private container group per tool class')

# (4)
pv = c.get('provenance') or {}
if not {'tool-response', 'retrieved-report'} <= set(pv.get('untrusted') or []) or set(pv.get('trusted') or []) & set(pv.get('untrusted') or []):
    errors.append('(4) tool responses and retrieved reports are untrusted, and nothing is both')
if not 4 <= (pv.get('traced_run_words') or 0) <= 12 or not pv.get('instruction_markers'):
    errors.append('(4) the traced run is 4 to 12 words, and instruction markers are listed')

# (5)
it = c.get('integrity') or {}
if it.get('algorithm') != 'ES384' or (it.get('nonce_bytes') or 0) < 16 or not 0 < (it.get('valid_seconds') or 0) <= 300:
    errors.append('(5) requests are signed with ES384, a nonce of at least 16 bytes, and a life of at most five minutes')
if set(it.get('bound_fields') or []) != executor.FIELDS:
    errors.append(f'(5) the gateway binds {sorted(it.get("bound_fields") or [])}, but the executor verifies {sorted(executor.FIELDS)}')
if not str(it.get('signer', '')).startswith('id-mt2-planning-tool-gateway') or it.get('signer') in ids:
    errors.append('(5) only the planning tool gateway signs, never a tool identity')

# (6)
cov = load('infra', 'logging', 'coverage.yaml')['applications']
acting = {k for k, v in cov.items() if 'agent' in (v.get('classes') or [])}
listed = {x.get('agent') for x in c.get('paths') or [] if x.get('path') and x.get('mediated_by')}
for a in sorted(acting - listed):
    errors.append(f'(6) {a} can act, but no mediation path is listed for it')
if 'infra/agent-tools/gateway.py' not in str((cov.get('mission-planning-agent') or {}).get('agent_records_from', '')):
    errors.append('(6) the logging register does not name the gateway as the source of the planning agent records')
sandbox = open(p('infra', 'policy', 'coding-agent', 'sandbox.rego'), encoding='utf-8').read()
split = re.search(r'regex\.split\(`([^`]*)`', sandbox)
if not split or '|&|' not in split.group(1) + '|' or r'\n' not in split.group(1):
    errors.append('(6) the coding agent policy does not split a command at a lone ampersand and a newline')

# (7)
rc = c.get('route_check') or {}
kinds = {k for t in tasks.values() for k in t.get('submit_kinds') or []}
area_kinds = set(((actions.get('get_approved_areas') or {}).get('response', {}).get('areas', {}).get('items', {}).get('kind') or {}).get('values') or [])
op, rs = set(rc.get('operating_kinds') or []), set(rc.get('restrictive_kinds') or [])
if 'flight-plan' not in (rc.get('applies_to') or []) or set(rc.get('applies_to') or []) - kinds:
    errors.append('(7) the route check must apply to flight plans, and only to kinds a task submits')
if ((actions.get('submit_draft') or {}).get('params', {}).get(rc.get('param')) or {}).get('type') != 'text':
    errors.append('(7) the route check reads no text parameter of submit_draft')
if not op or not rs or op & rs or op | rs != area_kinds:
    errors.append(f'(7) the operating and restrictive kinds must split the area kinds {sorted(area_kinds)}')
if not 2 <= (rc.get('max_waypoints') or 0) <= 1000:
    errors.append('(7) the route check allows between 2 and 1,000 waypoints')
if 'route_check.check(' not in open(p('infra', 'agent-tools', 'gateway.py'), encoding='utf-8').read():
    errors.append('(7) the gateway does not run the route check')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"Agent tools: {len(tasks)} tasks over {len(actions)} contracted actions in {len(tools)} sandboxed tool classes, "
      f"signed requests, and {len(c['paths'])} mediation paths for {len(listed)} agents")
