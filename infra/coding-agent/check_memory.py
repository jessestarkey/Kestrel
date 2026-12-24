"""Check the AI agent memory register. AI-8.15.1 to AI-8.15.3, under AISP Section 9.

The rules:
  (1) Every agent in the agent register has a memory entry. Persistent memory needs a
      review board decision on the agent's own use case, and an agent whose actions reach
      the fleet keeps session memory or none.
  (2) The persistent store's index definition names the index, carries a customer-managed
      key that the key register holds for the store's managed service, and that service
      sits in the same spoke as the key.
  (3) Every label field is a field of the index, and the fields the module seals are the
      label without the keyed hash itself.
  (4) The scopes, the allowed origins, the origins that need approval, and the note size
      equal the memory policy's data, a write from processed content is refused and
      alerts, and retention is a whole number of days.
  (5) Memory stays turned off while the review board's condition on it is open or any
      screen scanner's model lacks an approved component catalog request.
  (6) Every instruction pattern compiles, the screen runs on store and recall and fails
      closed, and the recall markers are set.
  (7) The logging schema defines the memory records, and the detections read the
      processed-content write, the integrity failure, and the screen refusal.
  (8) AISP Section 9 states the retention, both coding agent scopes, the keyed hash, and
      screening on store and recall.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/coding-agent/check_memory.py [root]
"""
import ast, json, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
load = lambda *a: yaml.safe_load(open(p(*a), encoding='utf-8'))  # noqa: E731
reg = load('infra', 'coding-agent', 'memory.yaml')
agents = load('infra', 'identity', 'agents.yaml')['agents']
board = load('tools', 'ai', 'board.yaml')
catalog = load('tools', 'ai', 'catalog.yaml')
keys = load('infra', 'crypto', 'keys', 'cmk-register.yaml')['keys']
services = {s['id']: s for s in load('infra', 'network', 'service-integration.yaml')['services']}
schema = load('infra', 'logging', 'schema.yaml')
pol = json.load(open(p('infra', 'policy', 'coding-agent', 'data.json'), encoding='utf-8'))['agent_memory']
aisp = open(p('tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
errors = []

# (1) Every agent, and what memory it may keep.
by_agent = {a['agent']: a for a in reg['agents']}
decisions = {d['id']: d for d in board.get('decisions') or []}
for a in agents:
    m = by_agent.get(a['id'])
    if not m:
        errors.append(f"(1) {a['id']}: no memory entry")
        continue
    if m.get('memory') not in ('none', 'session', 'persistent'):
        errors.append(f"(1) {a['id']}: memory is none, session, or persistent")
    if m.get('memory') == 'persistent':
        d = decisions.get(m.get('approved_by'))
        if not d or d.get('use_case') != a['use_case']:
            errors.append(f"(1) {a['id']}: persistent memory needs a review board decision on {a['use_case']}")
        if m.get('reaches_fleet'):
            errors.append(f"(1) {a['id']}: reaches the fleet, so it keeps no persistent memory")
for name in by_agent:
    if name not in {a['id'] for a in agents}:
        errors.append(f'(1) {name}: not an agent in the agent register')
pers = reg['persistent']
if by_agent.get(pers['agent'], {}).get('memory') != 'persistent':
    errors.append(f"(1) {pers['agent']}: has a persistent store but no persistent memory entry")

# (2) The store, its key, and its service.
st = pers['store']
idx = json.load(open(p(*st['definition'].split('/')), encoding='utf-8'))
if idx.get('name') != st['index']:
    errors.append(f"(2) the index definition is named {idx.get('name')}, not {st['index']}")
ek = idx.get('encryptionKey') or {}
if ek.get('keyVaultKeyName') != st['key']['name'] or f"kv-kestrel-{st['key']['spoke']}." not in str(ek.get('keyVaultUri')):
    errors.append(f"(2) the index is not encrypted under {st['key']['spoke']}/{st['key']['name']}")
k = next((k for k in keys if k['spoke'] == st['key']['spoke'] and k['name'] == st['key']['name']), None)
svc = services.get(st['index'])
if not k or st['index'] not in (k.get('consumers') or []):
    errors.append(f"(2) the key register holds no {st['key']['spoke']}/{st['key']['name']} key for {st['index']}")
if not svc or svc['spoke'] != st['key']['spoke'] or svc.get('mode') != 'private-endpoint':
    errors.append(f"(2) {st['index']} is not a private endpoint service in {st['key']['spoke']}")

# (3) The label and the seal.
fields = {f['name'] for f in idx.get('fields', [])}
for f in pers['label'] + ['text']:
    if f not in fields:
        errors.append(f'(3) label field {f} is not a field of the index')
src = open(p('infra', 'coding-agent', 'memory.py'), encoding='utf-8').read()
sealed = next((ast.literal_eval(n.value) for n in ast.parse(src).body if isinstance(n, ast.Assign)
               and getattr(n.targets[0], 'id', '') == 'SEALED'), None)
if sealed != [f for f in pers['label'] if f != 'mac']:
    errors.append('(3) the module seals a different set of fields from the label')
if pers['integrity'].get('algorithm') != 'HMAC-SHA256' or 'hmac.new' not in src or 'compare_digest' not in src:
    errors.append('(3) each entry is sealed with HMAC-SHA256 and compared in constant time on recall')

# (4) The policy data.
scopes = {s: v['key_from'] for s, v in pers['scopes'].items()}
allowed = sorted(o for o, v in pers['origins'].items() if v.get('allowed'))
approval = sorted(o for o, v in pers['origins'].items() if v.get('approved_by'))
if pol.get('scopes') != scopes:
    errors.append(f"(4) the policy's scopes {pol.get('scopes')} differ from the register's {scopes}")
if sorted(pol.get('origins', [])) != allowed or sorted(pol.get('approval_required', [])) != approval:
    errors.append("(4) the policy's origins or approvals differ from the register's")
if pol.get('max_chars') != pers.get('max_chars'):
    errors.append("(4) the policy's note size differs from the register's")
pc = pers['origins'].get('processed-content') or {}
if pc.get('allowed') is not False or not pc.get('alert'):
    errors.append('(4) a write from processed content is refused and alerts')
if not isinstance(pers.get('retention_days'), int) or not 0 < pers['retention_days'] <= 366:
    errors.append('(4) retention is a whole number of days, at most a year')

# (5) Turned off until the condition and the scanners are settled.
open_conditions = [c for c in (decisions.get(by_agent.get(pers['agent'], {}).get('approved_by')) or {}).get('conditions') or []
                   if 'memory' in c.get('text', '') and not c.get('closed')]
requests = {r['id']: r for r in catalog.get('requests') or []}
unapproved = [s['name'] for s in pers['screen']['scanners'] if s.get('model') not in (None, 'none')
              and (requests.get(s.get('catalog_request')) or {}).get('status') != 'approved']
if pers['enabled'] and (open_conditions or unapproved):
    errors.append(f"(5) memory is turned on while {'the board condition is open' if open_conditions else 'scanners ' + ', '.join(unapproved) + ' lack an approved catalog request'}")
for s in pers['screen']['scanners']:
    if s.get('model') not in (None, 'none') and s.get('catalog_request') not in requests:
        errors.append(f"(5) scanner {s['name']} loads a model but names no catalog request")

# (6) The screen.
for pat in pers['screen']['instruction_patterns']:
    try:
        re.compile(pat)
    except re.error as e:
        errors.append(f'(6) pattern {pat} does not compile: {e}')
if sorted(pers['screen'].get('runs_on', [])) != ['recall', 'store'] or pers['screen'].get('fail') != 'closed':
    errors.append('(6) the screen runs on store and recall and fails closed')
if not {'InvisibleText', 'Regex'} <= {s['name'] for s in pers['screen']['scanners']}:
    errors.append('(6) the screen runs the hidden character and pattern scanners')
if not (pers.get('markers') or {}).get('begin') or not pers['markers'].get('end'):
    errors.append('(6) recalled entries are marked as memory')

# (7) Records and detections.
actions = set(schema['classes']['agent']['actions'])
for r in pers['records']:
    if r not in actions or r not in (schema.get('action_fields') or {}).get('agent', {}):
        errors.append(f'(7) the logging schema does not define the agent {r} record')
det = open(p(*pers['detections'].split('/')), encoding='utf-8').read()
for need in ('memory_origin=processed-content', 'memory_check=integrity', 'memory_check=screen'):
    if need not in det:
        errors.append(f'(7) no detection reads {need}')

# (8) The AISP.
sec9 = aisp.split('## 9.', 1)[1].split('\n## ', 1)[0] if '## 9.' in aisp else ''
for need in (f"{pers['retention_days']} days", 'repository memory', 'user memory', 'keyed hash', 'when it is stored and again when it is recalled'):
    if need not in sec9:
        errors.append(f'(8) AISP Section 9 does not state "{need}"')
if sec9.count(f"{pers['retention_days']} days") < len(scopes):
    errors.append(f"(8) AISP Section 9 does not give each of the {len(scopes)} scopes the {pers['retention_days']}-day retention")

if errors:
    print('Agent memory check failed:', *errors, sep='\n  ')
    sys.exit(1)
print(f"Agent memory: {len(reg['agents'])} agents, {pers['agent']} persistent with {len(scopes)} scopes, "
      f"{pers['retention_days']}-day retention, {'on' if pers['enabled'] else 'off until the board condition and the scanner models clear'}")
