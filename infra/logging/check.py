"""Check application logging against the rest of the repository. DE-2.4.1 to DE-2.4.5, DE-2.4.7, and DE-2.4.8.

The rules:
  (1) The schema answers AU-3: its required fields include the event type, time, place,
      source, outcome, and identity. Each class names its activity, each class field is
      a field the schema defines, and the runtime baseline probe's actions are all in
      the catalog.
  (2) The schema's sourcetype, index, and time format are the ones Splunk's applications
      source and the kestrel_parsing app use, and the library reads the schema rather
      than a copy of it.
  (3) Every first-party application in the inventory and every first-party application
      the edge publishes has a coverage entry. An entry the edge publishes writes web and
      security events, and an entry without web events says why.
  (4) Every workflow belongs to an application that writes workflow events, passes
      through initiation, approval, and completion, and uses only the schema's workflow
      actions. Every application that writes workflow events has a workflow.
  (5) Every API Management instance in the edge and AI gateway roots is listed, its
      diagnostic samples every call at the register's rate, and its gateway policy traces
      the calling principal at a severity the diagnostic's verbosity keeps.
  (6) Function apps are covered by the register's policy, which is in the resource
      logging initiative and writes a table log-tables.yaml routes.
  (7) ASP Section 3 names the schema and the coverage register.
  (8) DE-2.4.8. The agent class's tool-call record carries every field the design names,
      and every application whose use case can act writes agent records and names where
      they come from.
  (9) DE-2.4.6. Every application sends performance telemetry from a site, or says why
      it sends none. The logging root's Application Insights resource sits on the
      security workspace with shared keys and internet access off, joins the private link
      scope, and gives each service its own publisher. Splunk queries the register's
      inputs into the apm source, and the Distro carries W3C trace context.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/logging/check.py [root]
"""
import json, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()  # noqa: E731
load = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
schema = load('infra', 'logging', 'schema.yaml')
cov = load('infra', 'logging', 'coverage.yaml')
errors = []

# (1) The schema.
AU3 = {'class', 'action', 'time', 'app', 'host', 'src', 'result', 'user'}
missing = AU3 - set(schema.get('required', {}))
if missing:
    errors.append(f'the schema does not require {", ".join(sorted(missing))}, so a record could miss an AU-3 element')
fields = set(schema.get('required', {})) | set(schema.get('optional', {}))
classes = schema.get('classes', {})
for name, c in classes.items():
    # Feedback records are defined by Continuous Authentication of Feedback/Retraining
    # Data, model records by Model Drift Detection and Alerting, and risk acceptance records
    # by Risk Acceptance and Approval Log, rather than by an Application/API Logging activity.
    if not re.fullmatch(r'DE-2\.4\.\d|AI-7\.4\.1|AI-9\.1\.1|AI-6\.4\.2', str(c.get('activity', ''))):
        errors.append(f'class {name} names no Application/API Logging activity')
    for f in (schema.get('class_fields') or {}).get(name, []):
        if f not in fields:
            errors.append(f'class {name} needs {f}, which the schema does not define')
actions = {a for c in classes.values() for a in c.get('actions', [])}
probe = read('infra', 'kubernetes', 'runtime-baseline', 'probe.py')
probe_events = re.search(r"^EVENTS = \[(.*?)\]", probe, re.M)
probe_events = set(re.findall(r"'([^']+)'", probe_events.group(1))) if probe_events else set()
for a in set(schema.get('probe_actions', [])) | probe_events:
    if a not in actions:
        errors.append(f'the runtime baseline probe looks for action {a}, which no class defines')
if set(schema.get('probe_actions', [])) != probe_events:
    errors.append('probe_actions must match the runtime baseline probe\'s EVENTS')

# (2) Splunk and the library.
app_src = next((s for s in load('infra', 'splunk', 'sources.yaml')['sources'] if s['id'] == 'applications'), {})
if app_src.get('index') != schema.get('index') or (app_src.get('parser') or {}).get('sourcetype') != schema.get('sourcetype'):
    errors.append('the schema\'s index and sourcetype must be the applications source\'s')
render = read('infra', 'splunk', 'render.py')
fmt = re.search(r"'kestrel:app': \{[^}]*'TIME_FORMAT': '([^']+)'", render)
if not fmt or fmt.group(1) != schema.get('time_format'):
    errors.append('the schema\'s time format must be the one kestrel_parsing reads for kestrel:app')
lib = cov.get('library', {})
if not os.path.exists(os.path.join(ROOT, str(lib.get('module')))):
    errors.append(f'the library module {lib.get("module")} does not exist')
else:
    code = read(lib['module'])
    if "'schema.yaml'" not in code or "SCHEMA['sourcetype']" not in code or "SCHEMA['index']" not in code:
        errors.append('the library must read schema.yaml and send its sourcetype and index')
if not str(lib.get('package', '')).startswith('kestrel-'):
    errors.append('the library is published under a reserved kestrel- name')

# (3) Coverage.
inv = load('infra', 'inventory', 'applications.yaml')['applications']
edge_vars = read('infra', 'landing-zone', 'edge', 'kestrel.auto.tfvars')
edge_apps = {m[1]: m[2] for m in re.finditer(r'^\s+([\w-]+)\s*=\s*\{([^\n]*)\}', edge_vars, re.M) if 'host =' in m[2]}
own_edge = {k for k, v in edge_apps.items() if re.search(r'client_code\s*=\s*"(first-party|none)"', v)}
apps = cov.get('applications') or {}
by_inv = {a.get('inventory'): k for k, a in apps.items() if a.get('inventory')}
by_edge = {a.get('edge'): k for k, a in apps.items() if a.get('edge')}
for k, r in inv.items():
    if r.get('origin') == 'first-party' and r.get('lifecycle') != 'retired' and k not in by_inv:
        errors.append(f'first-party application {k} has no coverage entry')
for k in sorted(own_edge):
    if k not in by_edge:
        errors.append(f'the edge publishes {k}, which has no coverage entry')
for k, a in apps.items():
    if a.get('inventory') and a['inventory'] not in inv:
        errors.append(f'{k}: names inventory record {a["inventory"]}, which does not exist')
    if a.get('edge') and a['edge'] not in edge_apps:
        errors.append(f'{k}: names edge application {a["edge"]}, which the edge does not publish')
    for c in a.get('classes') or []:
        if c not in classes:
            errors.append(f'{k}: writes class {c}, which the schema does not define')
    if a.get('edge') and not {'web', 'security'} <= set(a.get('classes') or []):
        errors.append(f'{k}: is published at the edge, so it writes web and security events')
    if 'web' not in (a.get('classes') or []) and not a.get('no_interface'):
        errors.append(f'{k}: writes no web events and does not say why')

# (4) Workflows.
wf = cov.get('workflows') or {}
for k, w in wf.items():
    owner = apps.get(w.get('application'), {})
    if 'workflow' not in (owner.get('classes') or []):
        errors.append(f'workflow {k}: its application {w.get("application")} does not write workflow events')
    steps = set(w.get('steps') or [])
    if steps - set(classes.get('workflow', {}).get('actions', [])):
        errors.append(f'workflow {k}: uses steps the schema does not define')
    if not {'initiated', 'approved', 'completed'} <= steps:
        errors.append(f'workflow {k}: must record initiation, approval, and completion')
for k, a in apps.items():
    if 'workflow' in (a.get('classes') or []) and k not in {w.get('application') for w in wf.values()}:
        errors.append(f'{k}: writes workflow events but has no workflow in the register')

# (5) API gateways.
ROOTS = {load('infra', 'network', 'api-protection.yaml')['gateway']['name']: 'infra/landing-zone/edge/api-management.tf',
         load('infra', 'network', 'ai-gateway.yaml')['gateway']['name']: 'infra/landing-zone/ai-gateway/main.tf'}
names = {n for n, f in ROOTS.items() if 'resource "azurerm_api_management" ' in read(*f.split('/'))}
if names != set(cov.get('gateways') or {}):
    errors.append('every API Management instance in the edge and AI gateway roots, and only those, is in the gateway list')
for k, g in (cov.get('gateways') or {}).items():
    if ROOTS.get(k) != g.get('root') or not g.get('policy') or not g.get('principal_trace'):
        errors.append(f'{k}: names its root, its gateway policy, and the trace metadata that carries the principal')
        continue
    apim_tf = read(*g['root'].split('/'))
    diag = re.search(r'resource "azurerm_api_management_diagnostic" "\w+" \{(.*?)\n\}', apim_tf, re.S)
    rate = re.search(r'sampling_percentage\s*=\s*(\d+)', diag.group(1)) if diag else None
    verbosity = re.search(r'verbosity\s*=\s*"(\w+)"', diag.group(1)) if diag else None
    if not rate or int(rate.group(1)) != g.get('sampling_percentage') or g.get('sampling_percentage') != 100:
        errors.append(f'{k}: the diagnostic must sample every call')
    policy = read(*g['policy'].split('/'))
    trace = re.search(r'<trace [^>]*severity="(\w+)"[^>]*>(.*?)</trace>', policy, re.S)
    order = ['verbose', 'information', 'error']
    if not trace or f'name="{g["principal_trace"]}"' not in trace.group(2):
        errors.append(f'{k}: the gateway policy must trace the calling principal')
    elif not verbosity or order.index(trace.group(1)) < order.index(verbosity.group(1)):
        errors.append(f'{k}: the trace\'s severity is below the diagnostic\'s verbosity, so it would not be logged')

# (6) Function apps.
sl = cov.get('serverless') or {}
init = json.loads(read('infra', 'policy', 'azure', 'initiatives', 'kestrel-resource-logging.json'))
if sl.get('policy') not in {r['policyDefinitionName'] for r in init['properties']['policyDefinitions']}:
    errors.append(f'function app logging policy {sl.get("policy")} is not in the resource logging initiative')
else:
    d = json.loads(read('infra', 'policy', 'azure', 'definitions', sl['policy'] + '.json'))
    if 'Microsoft.Web/sites' not in json.dumps(d['properties']['policyRule']['if']) or 'functionapp' not in json.dumps(d['properties']['policyRule']['if']):
        errors.append(f'{sl["policy"]}: must target function apps')
tables = load('infra', 'policy', 'azure', 'log-tables.yaml')['types'].get('microsoft.web/sites', {}).get('tables', {})
if sl.get('table') not in tables.values():
    errors.append(f'log-tables.yaml does not route {sl.get("table")} for function apps')

# (7) The plan.
asp = read('tools', 'github', 'wiki', 'Application-Security-Plan.md')
sec3 = asp.split('## 3. ', 1)[-1].split('\n## 4. ', 1)[0]
for f in ('infra/logging/schema.yaml', 'infra/logging/coverage.yaml'):
    if f not in sec3:
        errors.append(f'ASP Section 3 must name {f}')

# (8) Agentic tool-call records.
DESIGN = {'tool', 'parameters', 'tool_result', 'plan_step', 'approval', 'delegation', 'policy_decision', 'policy_reason',
          'agent_session', 'trace_id', 'termination_reason', 'disposition', 'time'}
agent_fields = set(schema.get('required', {})) | set((schema.get('class_fields') or {}).get('agent', [])) | \
    {f for fs in ((schema.get('action_fields') or {}).get('agent') or {}).values() for f in fs} | ({'tool_result'} if 'tool_result' in fields else set())
if 'agent' not in classes or DESIGN - agent_fields:
    errors.append(f'the agent class does not carry {", ".join(sorted(DESIGN - agent_fields)) or "its records"}')
if set(schema.get('dispositions') or []) != {'dispatched', 'blocked', 'escalated'}:
    errors.append('an agent record is dispatched, blocked, or escalated')
uses = {u['id']: u for u in load('tools', 'ai', 'use-cases.yaml')['use_cases']}
for k, r in inv.items():
    if str(uses.get(r.get('ai_use_case'), {}).get('can_act', '')).startswith('Yes'):
        a = apps.get(by_inv.get(k), {})
        if 'agent' not in (a.get('classes') or []) or not a.get('agent_records_from'):
            errors.append(f'{k}: its use case can act, so it writes agent records and names where they come from')

# (9) Application performance telemetry.
apm = cov.get('apm') or {}
svc = apm.get('services') or {}
excl = apm.get('excluded') or {}
for name in apps:
    if name in svc and svc[name] not in ('cloud', 'data-center'):
        errors.append(f'apm: {name} runs from {svc[name]}, which is neither cloud nor data-center')
    elif name not in svc and not str(excl.get(name) or '').strip():
        errors.append(f'apm: {name} sends no performance telemetry and says nothing about why')
for name in set(svc) | set(excl):
    if name not in apps:
        errors.append(f'apm: {name} is not an application in the coverage register')
if apm.get('trace_context') != 'w3c':
    errors.append('apm: the instrumentation must carry W3C trace context, so a request joins its records on trace_id')
root = apm.get('root', 'infra/landing-zone/logging')
tf = read(*root.split('/'), 'main.tf')
ai = re.search(r'resource "azurerm_application_insights" "(\w+)" \{(.*?)\n\}', tf, re.S)
if not ai or f'"{apm.get("resource")}"' not in ai.group(2):
    errors.append(f'apm: the logging root holds no Application Insights resource named {apm.get("resource")}')
else:
    body = ai.group(2)
    for want in ('workspace_id                 = azurerm_log_analytics_workspace.security.id', 'local_authentication_enabled = false',
                 'internet_ingestion_enabled   = false', 'internet_query_enabled       = false'):
        if want not in body:
            errors.append(f'apm: the Application Insights resource lacks {want.split()[0]} as the design sets it')
    if f'linked_resource_id  = azurerm_application_insights.{ai.group(1)}.id' not in tf:
        errors.append('apm: Application Insights does not join the private link scope')
    if 'role_definition_name = "Monitoring Metrics Publisher"' not in tf or f'scope                = azurerm_application_insights.{ai.group(1)}.id' not in tf:
        errors.append('apm: the publishers do not hold Monitoring Metrics Publisher on the resource')
tfv = read(*root.split('/'), 'kestrel.auto.tfvars')
pubs = re.search(r'apm_publishers\s*=\s*\{(.*?)\}', tfv, re.S)
pubs = set(re.findall(r'"([\w-]+)"\s*=', pubs.group(1))) if pubs else set()
if pubs != set(svc):
    errors.append(f'apm: the publishers {sorted(pubs)} do not match the services {sorted(svc)}')
plat = load('infra', 'splunk', 'platform.yaml')
kql = {q['name']: q for q in plat['cloud_inputs']['kql']}
for i in apm.get('inputs') or []:
    if i not in kql or kql[i]['index'] != 'app':
        errors.append(f'apm: Splunk has no {i} query into the app index')
    elif 'OperationId' not in kql[i]['query']:
        errors.append(f'apm: the {i} query drops the operation ID, so a failure cannot join its records')
if not apm.get('inputs'):
    errors.append('apm: the register names no Splunk inputs')
srcs = {s['id']: s for s in load('infra', 'splunk', 'sources.yaml')['sources']}
if srcs.get(apm.get('source'), {}).get('outcome') != 'DE-2.4':
    errors.append(f'apm: {apm.get("source")} is not an Application/API Logging source in sources.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Application logging: {len(classes)} event classes, {len(apps)} applications, {len(wf)} workflows, '
      f'{len(cov.get("gateways") or {})} gateway, function apps under {sl.get("policy")}, and {len(svc)} services sending performance telemetry')
