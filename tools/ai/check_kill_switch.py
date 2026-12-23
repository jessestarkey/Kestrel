"""Check the rollback and kill-switch register. AI-8.14.1 to AI-8.14.3, under AISP
Section 7.

The rules:
  (1) Rollback. Each first-party model serves as a warm blue-green pair, the rollback tool
      exists and an ML cluster administrator runs it, every mission criticality a
      first-party model carries has a recovery time, a target must still be certified in
      the registry, and the edge revert is a response action Fleet Operations runs.
  (2) Kill switches. Every model API and every admitted principal in the gateway register
      has a switch, and no other does. An API's owner is its model's owning team, a
      principal's is its application's, and each API names its safe mode and fallback.
      The automatic trip has its counts, and every monitor trigger names a SADD activity.
  (3) Containment. Only agent-class principals are contained, the levels run in order from
      none to suspended, termination is the agent-sessions-end action and the identity
      suspension playbook, every signal names a level and a detection that exists, and a
      snapshot comes before suspension and termination.
  (4) The gateway. The gateway root builds every switch and level from this file and
      ignores later value changes, and each API's policy reads them.
  (5) The AISP describes all three.

Run from the repository root:
    python tools/ai/check_kill_switch.py [kill-switch.yaml] [AI-ML-Security-Plan.md] [main.tf]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3
R = yaml.safe_load(open(args[0] or os.path.join(HERE, 'kill-switch.yaml'), encoding='utf-8'))
AISP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
GW_DIR = os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway')
MAIN = open(args[2] or os.path.join(GW_DIR, 'main.tf'), encoding='utf-8').read()
POLICY = open(os.path.join(GW_DIR, 'policies', 'model.xml.tftpl'), encoding='utf-8').read()


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


GW = y('infra', 'network', 'ai-gateway.yaml')
INV = y('infra', 'inventory', 'applications.yaml')
ACTIONS = y('infra', 'response', 'threat-protection.yaml')['actions']
PLAYBOOKS = {p['id']: p for p in y('infra', 'splunk', 'playbooks.yaml')['playbooks']}
SADD = open(os.path.join(ROOT, 'docs', '03-sadd', '06-artificial-intelligence.md'), encoding='utf-8').read()
DETECTIONS = {d['name'] for f in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
              for d in (yaml.safe_load(open(f, encoding='utf-8')) or {}).get('detections') or []}
LEVELS = ['none', 'warn', 'rate-limited', 'read-only', 'suspended']
errors = []

# (1) Rollback.
rb = R.get('rollback') or {}
if rb.get('pair') != 'blue-green' or not isinstance(rb.get('warm_replicas'), int) or rb['warm_replicas'] < 1:
    errors.append('(1) the prior version stays warm, at least one replica, in a blue-green pair')
if not os.path.exists(os.path.join(ROOT, str(rb.get('tool')))):
    errors.append(f"(1) the rollback tool {rb.get('tool')} is missing")
if rb.get('operator') != 'KESTREL ML Cluster Administrators':
    errors.append('(1) an ML cluster administrator runs the rollback')
first_party = {k: m for k, m in INV['models'].items() if m.get('origin') == 'first-party'}
for k, m in sorted(first_party.items()):
    if not isinstance((rb.get('recovery_minutes') or {}).get(m.get('mission_criticality')), int):
        errors.append(f"(1) {k}: no recovery time for {m.get('mission_criticality')}")
if 'serving_config' not in (rb.get('restores') or []):
    errors.append('(1) a rollback restores the whole serving configuration')
if not any('kestrel.certified' in str(t) for t in rb.get('target_rules') or []):
    errors.append('(1) a target must still be certified in the registry, so a withdrawn version is refused')
edge = rb.get('edge') or {}
act = ACTIONS.get(edge.get('revert_action')) or {}
if 'Fleet Operations' not in str(act.get('group')) or edge.get('operated_by') != 'Fleet Operations' or not edge.get('detection_off'):
    errors.append('(1) the edge revert is a Fleet Operations response action, and the operator can turn onboard detection off')
mr = ACTIONS.get('model-rollback') or {}
if 'rollback.py' not in str(mr.get('how')) or mr.get('runs') != 'manual':
    errors.append('(1) the model-rollback response action is the rollback tool, run by hand with no pipeline')

# (2) Kill switches.
sw = R.get('switches') or {}
apis, principals = sw.get('apis') or {}, sw.get('principals') or {}
if set(apis) != set(GW['apis']):
    errors.append(f"(2) the API switches {sorted(apis)} differ from the gateway's APIs {sorted(GW['apis'])}")
callers = {c['principal']: c for c in GW['callers']}
if set(principals) != set(callers):
    errors.append(f'(2) the use case switches {sorted(principals)} differ from the admitted principals {sorted(callers)}')
for a, s in apis.items():
    model = INV['models'].get((GW['apis'].get(a) or {}).get('model'), {})
    if s.get('owner') != model.get('owner'):
        errors.append(f"(2) {a}: its owner {s.get('owner')!r} is not its model's owner {model.get('owner')!r}")
    if s.get('safe_mode') not in ('refusal', 'fallback', 'human-handoff') or not str(s.get('fallback', '')).strip():
        errors.append(f'(2) {a}: names no safe mode and fallback')
for p, s in principals.items():
    app = INV['applications'].get((callers.get(p) or {}).get('application'), {})
    if p in callers and s.get('owner') != app.get('owner'):
        errors.append(f"(2) {p}: its owner {s.get('owner')!r} is not its application's owner {app.get('owner')!r}")
if sw.get('safe_mode_status') != 503 or not sw.get('safe_mode_header'):
    errors.append('(2) safe mode answers 503 with its header')
au = sw.get('automatic') or {}
if not all(isinstance(au.get(k), int) and au[k] > 0 for k in ('backend_errors', 'window_seconds', 'hold_seconds')):
    errors.append('(2) the automatic trip needs its fault count, window, and hold')
for t in sw.get('monitor_triggers') or []:
    if not re.search(rf"^- \*\*{re.escape(str(t.get('monitor')))}: ", SADD, re.M):
        errors.append(f"(2) the trigger {t.get('condition')!r} names {t.get('monitor')}, which is not a SADD activity")
man = sw.get('manual') or {}
if not os.path.exists(os.path.join(ROOT, str(man.get('tool')))) or not man.get('reinstate'):
    errors.append('(2) the manual path names its tool and how a switch is reinstated')

# (3) Containment.
ct = R.get('containment') or {}
for a in ct.get('agents') or []:
    if (callers.get(a) or {}).get('class') != 'agent':
        errors.append(f'(3) {a}: is not an agent-class principal')
agents = {p for p, c in callers.items() if c.get('class') == 'agent'}
if set(ct.get('agents') or []) != agents:
    errors.append(f'(3) every agent principal is contained: {sorted(agents)}')
if [lv.get('level') for lv in ct.get('levels') or []] != LEVELS:
    errors.append(f'(3) the levels run {LEVELS}')
term = ct.get('terminate') or []
if 'agent-sessions-end' not in term or 'agent-sessions-end' not in ACTIONS:
    errors.append('(3) termination ends the sessions with the agent-sessions-end action')
pb = [p for p in term if p in PLAYBOOKS]
if not pb or 'identity-suspend' not in (PLAYBOOKS[pb[0]].get('steps') or []):
    errors.append('(3) termination includes the playbook that suspends the identity')
for s in ct.get('signals') or []:
    if s.get('level') not in LEVELS[1:]:
        errors.append(f"(3) {s.get('signal')}: level {s.get('level')!r} is not a containment level")
    if s.get('detection') not in DETECTIONS:
        errors.append(f"(3) {s.get('signal')}: the detection {s.get('detection')!r} does not exist")
snap = ct.get('snapshot') or {}
if set(snap.get('before') or []) != {'suspended', 'terminate'} or not os.path.exists(os.path.join(ROOT, str(snap.get('tool')))):
    errors.append('(3) the snapshot tool runs before suspension and termination')

# (4) The gateway.
for res in ('switch', 'containment'):
    block = re.search(rf'resource "azurerm_api_management_named_value" "{res}" \{{(.*?)\n\}}', MAIN, re.S)
    if not block or 'ignore_changes = [value]' not in block.group(1):
        errors.append(f'(4) the {res} named values must ignore later value changes, so an apply never resets one')
if 'tools/ai/kill-switch.yaml' not in MAIN:
    errors.append('(4) the gateway root builds the switches from this register')
for need in ('{{kill-${api}}}', '${kill_map}', '${contain_map}', 'read-only', 'suspended'):
    if need not in POLICY:
        errors.append(f'(4) the model policy does not read {need}')

# (5) The AISP.
for label, act_id in (('Rollback', 'AI-8.14.1'), ('Kill switches', 'AI-8.14.2'), ('Agent containment', 'AI-8.14.3')):
    if not re.search(rf'^\*\*{label}\.\*\* \*Traces to {re.escape(act_id)}\.\*', AISP, re.M):
        errors.append(f'(5) the AISP has no {label} paragraph tracing to {act_id}')
if 'kill-switch.yaml' not in AISP:
    errors.append('(5) the AISP links the register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(first_party)} first-party models with a warm rollback, {len(apis)} API and {len(principals)} use case kill switches, '
      f"and {len(ct['agents'])} agents on {len(LEVELS)} containment levels with {len(ct.get('signals') or [])} signals")
