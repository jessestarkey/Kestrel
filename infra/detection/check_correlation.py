"""Check KESTREL's correlated threat detection and its indicator feed. DE-1.3.1 to DE-1.3.6.

The rules:
  (1) Surface and entities. Every entity kind names its fields and forms, and each lookup
      it resolves through is rendered into the detection app or written by a report. A
      kind with no lookup says why.
  (2) Engines. Each correlation engine is a product the SIP selects for DE-1.3, its
      detection exists, and its alerts reach Splunk through a source that exists. Every
      detection source in the endpoint response baseline correlates in an engine here,
      and the Defender XDR engine receives exactly the products the baseline sends it.
  (3) Enrichment. The triage playbooks add the enrichment field, which says that a
      missing match lowers and closes nothing, and enrichment is context, not a verdict.
  (4) Rules as code. There is one rule store, the pipeline validates, backtests, judges,
      and promotes from it on the protected release runner, the Security Team owns the
      store under CODEOWNERS, the deployer role searches every index the rules may read,
      the backtest budget covers every severity, and every custom rule exists.
      The AI estate's rules each name an ATLAS technique and their kind, content-pattern
      rules are paired with behavioral ones, and each agent behavior the design names has
      its rule. DE-1.3.7.
  (5) Indicator feed. The lowest tier starts at the vetting register's admit_at, the
      hand-off keeps what vetting says it carries, the SIEM takes every observable
      vetting admits, the firewall list is the one both deny rules read, ahead of every
      allow rule, with its address in the Panorama values, the DNS zone is a local zone
      the resolvers apply, the endpoint reserve covers the Security Team's own register,
      and the feed never blocks the private ranges.
  (6) CMP Section 11 links this file and the feed register.

Run from the repository root:
    python infra/detection/check_correlation.py [correlation] [ioc-feed] [detections-dir]
"""
import glob, ipaddress, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 3


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def text(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


C = yaml.safe_load(open(args[0] or os.path.join(HERE, 'correlation.yaml'), encoding='utf-8'))
F = yaml.safe_load(open(args[1] or os.path.join(HERE, 'ioc-feed.yaml'), encoding='utf-8'))
DET_DIR = args[2] or os.path.join(ROOT, 'infra', 'splunk', 'detections')
detections = {d['name'] for p in glob.glob(os.path.join(DET_DIR, '*.yaml')) for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']}
sources = {s['id']: s for s in y('infra', 'splunk', 'sources.yaml')['sources']}
indexes = set(y('infra', 'splunk', 'sources.yaml')['indexes'])
reports = [r for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'reports', '*.yaml')) for r in yaml.safe_load(open(p, encoding='utf-8'))['reports']]
transforms = text('infra', 'splunk', 'apps', 'kestrel_detections', 'default', 'transforms.conf')
errors = []

# (1)
for kind, e in C['entities'].items() if isinstance(C.get('entities'), dict) else []:
    if not e.get('fields') or not e.get('forms'):
        errors.append(f'entity {kind}: names no fields or no forms')
    if not e.get('lookups') and not e.get('why_none'):
        errors.append(f'entity {kind}: resolves through no lookup and says no reason')
    for lk in e.get('lookups') or []:
        n = lk['name']
        rendered = f'[{n}]' in transforms
        written = any(f'outputlookup {n}.csv' in r['search'] for r in reports if r['name'] in lk.get('written_by', ''))
        if not (rendered or written):
            errors.append(f'entity {kind}: lookup {n} is neither rendered nor written by the report it names')
if not C.get('entities', {}).get('account') or not C['entities'].get('host'):
    errors.append('entities: accounts and hosts must both resolve')

# (2)
sel = re.search(r"'DE-1\.3': dict\(tools=\[([^\]]*)\]", text('tools', 'sip', 'selections.py'))
tools = set(re.findall(r"'([a-z0-9]+)'", sel.group(1))) if sel else set()
names = {'defender-xdr': 'mdxdr', 'splunk-es': 'splunkes'}
engines = C.get('engines') or {}
for eid, e in engines.items():
    if names.get(eid) not in tools:
        errors.append(f'engine {eid}: not a product the SIP selects for DE-1.3')
    if e.get('detection') not in detections:
        errors.append(f"engine {eid}: its detection {e.get('detection')} does not exist")
    if eid == 'defender-xdr' and e.get('reaches_splunk') not in sources:
        errors.append(f"engine {eid}: its alerts reach Splunk through {e.get('reaches_splunk')}, which is not a source")
xdr = y('infra', 'endpoint', 'response.yaml')['xdr']['sources']
for s in xdr:
    if s['correlates_in'] not in engines:
        errors.append(f"{s['source']}: correlates in {s['correlates_in']}, which is not an engine here")
want = {s['product'] for s in xdr if s['correlates_in'] == 'defender-xdr'}
if 'defender-xdr' in engines and set(engines['defender-xdr'].get('receives') or []) != want:
    errors.append(f'defender-xdr: receives must be the products the endpoint response baseline sends it, {sorted(want)}')

# (3)
en = C.get('enrichment') or {}
auto = y('infra', 'splunk', 'automation.yaml')
field = (auto['incidents'].get('enrichment') or {}).get(en.get('field'))
if not field:
    errors.append(f"enrichment: the triage playbooks do not add {en.get('field')}")
elif 'never lowers' not in str(field.get('on_missing', '')):
    errors.append('enrichment: a missing match must be recorded without lowering or closing the finding')
if en.get('context_not_verdict') is not True:
    errors.append('enrichment: must add context and never a verdict')
if not any('enrich' in (p.get('actions') or []) for p in auto['playbooks'].values()):
    errors.append('enrichment: no triage playbook enriches')

# (4)
r = C.get('rules') or {}
if os.path.normpath(os.path.join(ROOT, r.get('store', ''))) != os.path.normpath(os.path.join(ROOT, 'infra', 'splunk', 'detections')):
    errors.append('rules: the store must be infra/splunk/detections, the one store render.py reads')
pipe_path = os.path.join(ROOT, r.get('pipeline', 'missing'))
pipe = open(pipe_path, encoding='utf-8').read() if os.path.isfile(pipe_path) else ''
for need in ('render.py --check', 'backtest.py plan', 'backtest.py judge', 'deploy_detections.py', 'tags: [release]', 'CI_COMMIT_REF_PROTECTED == "true"'):
    if need not in pipe:
        errors.append(f'rules: the pipeline does not run {need}')
if pipe and pipe.index('backtest.py judge') > pipe.index('deploy_detections.py'):
    errors.append('rules: the pipeline must judge the backtest before it promotes')
owners = text('infra', 'gitlab', 'CODEOWNERS')
sec = owners[owners.find('[Security Team review]'):]
if '/infra/splunk/' not in sec:
    errors.append('rules: the Security Team must own infra/splunk/ under CODEOWNERS')
dep = next((c for c in y('infra', 'identity', 'roles.yaml')['custom_roles']['splunk'] if c['role'] == r.get('deploy', {}).get('identity')), None)
if not dep:
    errors.append('rules: the deploy identity is not a Splunk custom role')
elif 'search' not in dep['capabilities'] or set(dep.get('search_indexes') or []) != indexes:
    errors.append('rules: the deployer must search exactly the indexes sources.yaml defines, to backtest')
sevs = set(y('infra', 'splunk', 'routing.yaml')['severities'])
if set((r.get('backtest') or {}).get('budget_per_day', {})) != sevs:
    errors.append(f'rules: the backtest budget must cover every severity, {sorted(sevs)}')
coverage = set(y('infra', 'detection', 'coverage.yaml')['techniques'])
for c in r.get('custom') or []:
    if c['rule'] not in detections:
        errors.append(f"rules: custom rule {c['rule']} does not exist")
    if c.get('input') not in ('threat-model', 'gap', 'hunt', 'emulation'):
        errors.append(f"rules: custom rule {c['rule']} names no input")
    for t in c.get('techniques') or []:
        if t not in coverage:
            errors.append(f"rules: custom rule {c['rule']} names {t}, which the coverage statement does not list")

# (4b) The AI estate's rules. DE-1.3.7.
ai = C.get('ai_rules') or {}
custom = {c['rule']: c for c in r.get('custom') or []}
ai_names = set(ai.get('also') or [])
for f in ai.get('files') or []:
    path = os.path.join(DET_DIR, f)
    if not os.path.exists(path):
        errors.append(f'ai_rules: {f} is not a detection file')
        continue
    ai_names |= {d['name'] for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']}
kinds = set()
for n in sorted(ai_names):
    c = custom.get(n)
    if not c or c.get('input') != 'threat-model' or not any(str(t).startswith('AML.') for t in c.get('techniques') or []):
        errors.append(f'ai_rules: {n} has no custom entry naming the threat model and an ATLAS technique')
    elif c.get('kind') not in ('content-pattern', 'behavioral'):
        errors.append(f'ai_rules: {n} is neither a content-pattern nor a behavioral rule')
    else:
        kinds.add(c['kind'])
if kinds != {'content-pattern', 'behavioral'}:
    errors.append('ai_rules: the AI rules pair content-pattern rules with behavioral ones')
for behavior, n in (ai.get('design') or {}).items():
    if n not in ai_names:
        errors.append(f'ai_rules: the design names {behavior}, raised by {n}, which is not an AI rule')
if len(ai.get('design') or {}) < 5:
    errors.append('ai_rules: the design lists the five agent behaviors the SADD names')

# (5)
ti = y('tools', 'risk', 'threat-intel.yaml')
tiers = F.get('tiers') or {}
if not tiers or min(t['min_confidence'] for t in tiers.values()) != ti['vetting']['confidence']['admit_at']:
    errors.append('feed: the lowest tier must start at the vetting register\'s admit_at, so every admitted indicator lands in one')
if set(F['handoff']['keeps']) != set(ti['handoff']['carries']):
    errors.append('feed: the hand-off must keep what vetting says each indicator carries')
if ti['handoff']['to'] != 'Indicator of Compromise (IOC) Feed Management':
    errors.append('feed: the vetting register no longer hands off to this activity')
plat = F['platforms']
for obs in ti['vetting']['observables']:
    if obs not in plat['siem']['collections']:
        errors.append(f'feed: the SIEM takes no {obs}, which vetting admits')
rb = y('infra', 'network', 'rulebase.yaml')
lst = plat['firewall']['list']
if lst not in rb['dynamic_lists']:
    errors.append(f'feed: the firewall list {lst} is not a dynamic list in the rule base')
first_allow = next((i for i, x in enumerate(rb['rules']) if x['action'] == 'allow'), len(rb['rules']))
deny = [i for i, x in enumerate(rb['rules']) if x['action'] == 'deny' and (x['destination'] == [lst] or x['source'] == [lst])]
if len(deny) != 2 or any(i > first_allow for i in deny):
    errors.append(f'feed: two deny rules, one each way, must read {lst} ahead of every allow rule')
if f'"{plat["firewall"]["url"]}"' not in text('infra', 'network', 'panorama', 'kestrel.auto.tfvars'):
    errors.append('feed: the Panorama values do not fetch the list from the feed\'s address')
zones = {z['name']: z for z in y('infra', 'network', 'dns.yaml')['threat_defense']['zones']}
if zones.get(plat['dns']['zone'], {}).get('source') != 'local':
    errors.append(f"feed: {plat['dns']['zone']} is not a local zone the resolvers apply")
reg = y('infra', 'endpoint', 'indicators.yaml')
if plat['endpoint']['reserve_for_register'] < len(reg.get('file') or []) + len(reg.get('network') or []):
    errors.append('feed: the endpoint reserve is smaller than the Security Team\'s own indicator register')
nb = {ipaddress.ip_network(n) for n in F['never_block']['networks']}
for n in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16'):
    if ipaddress.ip_network(n) not in nb:
        errors.append(f'feed: never_block must hold {n}')
for d in ('Threat intelligence indicator matched', 'Indicator feed load failed'):
    if d not in detections:
        errors.append(f'feed: the detection {d} is missing')

# (6)
cmp = text('tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
s11 = cmp[cmp.find('## 11.'):cmp.find('## 12.')]
for f in ('infra/detection/correlation.yaml', 'infra/detection/ioc-feed.yaml'):
    if f not in s11:
        errors.append(f'CMP Section 11 does not link {f}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(C['entities'])} entity kinds resolved, {len(engines)} correlation engines, {len(r.get('custom') or [])} custom rules, "
      f"and {len(tiers)} indicator tiers across {len(plat)} platforms")
