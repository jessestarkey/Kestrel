"""Check the AI gateway's register, its root, and the firewall rules that lead to it.
AI-8.2.1, AI-8.2.2, AI-8.5.1, AI-8.5.2, and AI-8.1.2, under AISP Sections 2 and 7.

The rules:
  (1) Every model API is named with the ai- prefix and names a model in the use case inventory and a unit, and a
      generative API's catalog entry is one the vendor API register governs. Every
      application whose current use case runs on a model the gateway fronts has a caller
      admitted to that model's API.
  (2) Every caller names an application inventory record, a defined class, and defined
      APIs, and no principal appears twice.
  (3) Every class sets a request rate, a concurrency, and a total for each unit its
      callers consume. A class that serves people sets a per-user limit under its
      per-workload one, and no class lacks one if any of its callers serves people.
  (4) No single principal may take more than a quarter of an API's capacity a minute.
  (5) The automatic block has a positive threshold and lasts at least its window. Every
      durable block names a known principal, its reason, who decided it, its date, and
      its ticket, and a reinstatement path is written down.
  (6) The root admits exactly the register's principals, its policies count per
      principal and never per address, and the firewall sends F9, F16, F32, and F39 to
      the AI gateway's address in ML Prod's apim subnet.
  (7) AI-8.5.1 and AI-8.5.2. Every API names a closed JSON schema in the root, admits
      only JSON, and bounds its body within what validate-content checks, its nesting,
      and for a generative API its text. A chat request must name max_tokens, capped at
      the register's ceiling. A detection API names the model contract the transformer
      checks images against, with the same formats. The policy refuses an unknown
      content type, an oversized body, and any encoding but identity.
  (8) AI-8.1.2. Extraction scoring covers only models KESTREL owns, each with a contract
      that marks its responses. Every class calling one has a finite lifetime budget of
      at least 30 days of its daily quota. The thresholds rise in order, a suspension
      lasts at least its window, and the headers are the ones the transformer sets.

Run from the repository root: python infra/network/check_ai_gateway.py [ai-gateway.yaml]
"""
import datetime as dt, ipaddress, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'ai-gateway.yaml')
GATEWAY_ROOT = os.environ.get('AI_GATEWAY_ROOT', os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway'))
PEOPLE = ('interactive', 'agent')
FLOWS = ('F9', 'F16', 'F32', 'F39')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    if v == 'DATE-PENDING':
        return None
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def check():
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    apps = load('infra', 'inventory', 'applications.yaml')['applications']
    uses = {u['id']: u for u in load('tools', 'ai', 'use-cases.yaml')['use_cases'] if u['status'] != 'retired'}
    governed = {c for a in load('tools', 'ai', 'vendor-apis.yaml')['apis'] for c in a['catalog_ids']}
    clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = []
    apis, classes, callers = reg.get('apis') or {}, reg.get('classes') or {}, reg.get('callers') or []

    # (1)
    for name, a in apis.items():
        if not name.startswith('ai-'):
            errors.append(f'(1) {name}: a model API name starts with ai-, so the DMZ gateway detections leave it out')
        if a.get('unit') not in ('tokens', 'calls'):
            errors.append(f'(1) {name}: the unit is tokens or calls')
        if a.get('unit') == 'tokens' and a.get('catalog_id') not in governed:
            errors.append(f"(1) {name}: {a.get('catalog_id')} is not a model the vendor API register governs")
        if not any(a.get('model') in u['models'] for u in uses.values()):
            errors.append(f"(1) {name}: no current use case runs on {a.get('model')}")
    for app_id, app in apps.items():
        u = uses.get(app.get('ai_use_case'))
        if not u:
            continue
        for name, a in apis.items():
            if a.get('model') in u['models'] and not any(c.get('application') == app_id and name in (c.get('apis') or []) for c in callers):
                errors.append(f'(1) {app_id} runs {u["id"]} on {a.get("model")}, but no caller of {name} is admitted for it')

    # (2)
    principals = [c.get('principal') for c in callers]
    for c in callers:
        p = c.get('principal', '?')
        if principals.count(p) > 1:
            errors.append(f'(2) {p} appears more than once')
        if c.get('application') not in apps:
            errors.append(f"(2) {p}: {c.get('application')} is not in the application inventory")
        if c.get('class') not in classes:
            errors.append(f"(2) {p}: class {c.get('class')} is not defined")
        bad = set(c.get('apis') or []) - set(apis)
        if bad or not c.get('apis'):
            errors.append(f'(2) {p}: names no APIs, or undefined ones {sorted(bad)}')

    # (3) and (4)
    for name, cl in classes.items():
        w, u = cl.get('per_workload') or {}, cl.get('per_user')
        units = {apis[a]['unit'] for c in callers if c.get('class') == name for a in c.get('apis') or [] if a in apis}
        need = {'calls_per_minute', 'concurrency'}
        need |= {'tokens_per_minute', 'tokens_per_day'} if 'tokens' in units else set()
        need |= {'calls_per_day'} if 'calls' in units else set()
        missing = sorted(k for k in need if not isinstance(w.get(k), int) or w[k] <= 0)
        if missing:
            errors.append(f'(3) {name}: the per-workload limits lack {", ".join(missing)}')
        if name in PEOPLE and not u:
            errors.append(f'(3) {name}: a class that serves people sets a per-user limit')
        if u:
            if 'calls' in units:
                errors.append(f'(3) {name}: per-user limits count tokens, so the class calls only generative APIs')
            for k, v in u.items():
                if not isinstance(v, int) or v <= 0 or v > w.get(k, 0):
                    errors.append(f'(3) {name}: per-user {k} sits above its per-workload limit or is not positive')
        for c in callers:
            if c.get('class') != name:
                continue
            for a in c.get('apis') or []:
                api = apis.get(a) or {}
                cap, use = (api.get('capacity_tokens_per_minute'), w.get('tokens_per_minute')) if api.get('unit') == 'tokens' else (api.get('capacity_calls_per_minute'), w.get('calls_per_minute'))
                if not cap or not use or use * 4 > cap:
                    errors.append(f"(4) {c['principal']}: may take {use} of {a}'s {cap} a minute, more than a quarter")

    # (5)
    b = reg.get('blocking') or {}
    auto = b.get('automatic') or {}
    if not all(isinstance(auto.get(k), int) and auto[k] > 0 for k in ('refusals', 'window_seconds', 'block_seconds')) or auto['block_seconds'] < auto['window_seconds']:
        errors.append('(5) the automatic block needs a positive threshold, a window, and a block period no shorter than the window')
    if not b.get('reinstatement'):
        errors.append('(5) the reinstatement path is not written down')
    for e in b.get('blocked') or []:
        if e.get('principal') not in principals:
            errors.append(f"(5) the block list names {e.get('principal')}, which the gateway does not admit")
        if not all(e.get(k) for k in ('reason', 'by', 'date', 'ticket')):
            errors.append(f"(5) {e.get('principal')}: a block names its reason, who decided it, its date, and its ticket")
        elif day(e['date']) and day(e['date']) > clock:
            errors.append(f"(5) {e.get('principal')}: blocked after the demo clock")

    # (6)
    tfvars = open(os.path.join(GATEWAY_ROOT, 'kestrel.auto.tfvars'), encoding='utf-8').read()
    block = re.search(r'caller_app_ids\s*=\s*\{(.*?)\}', tfvars, re.S)
    ids = set(re.findall(r'^\s*([a-z0-9-]+)\s*=', block.group(1), re.M)) if block else set()
    if ids != set(principals):
        errors.append(f'(6) the root admits {sorted(ids ^ set(principals))} differently from the register')
    pol = ''.join(open(os.path.join(GATEWAY_ROOT, 'policies', f), encoding='utf-8').read() for f in ('global.xml.tftpl', 'model.xml.tftpl'))
    if 'IpAddress' in pol or 'validate-azure-ad-token' not in pol:
        errors.append('(6) the policies validate each Entra token and never count by address')
    for key in re.findall(r'counter-key="([^"]*)"', pol):
        if 'caller' not in key:
            errors.append(f'(6) a counter key does not count per principal: {key}')
    rb = load('infra', 'network', 'rulebase.yaml')
    spoke = open(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', reg['gateway']['spoke'] + '.tfvars'), encoding='utf-8').read()
    sub = re.search(rf'^\s*{reg["gateway"]["subnet"]}\s*=\s*"([0-9./]+)"', spoke, re.M)
    gw = rb['addresses'].get('ml-prod-ai-gateway')
    if not sub or not gw or not ipaddress.ip_network(gw).subnet_of(ipaddress.ip_network(sub.group(1))):
        errors.append('(6) the ml-prod-ai-gateway address is not inside the spoke subnet the register names')
    for f in FLOWS:
        rules = [r for r in rb['rules'] if f in r.get('flows', []) and r.get('action') == 'allow' and 'ml-prod' in r.get('to', [])]
        if not rules or any(r['destination'] != ['ml-prod-ai-gateway'] for r in rules):
            errors.append(f'(6) {f} must reach ML Prod only at the AI gateway')

    errors += check_inputs(reg, apis, pol)
    errors += check_extraction(reg, apis, callers, classes, pol)
    return errors


def check_inputs(reg, apis, pol):
    """Rule (7), AI-8.5.1 and AI-8.5.2."""
    errors = []
    rules = reg.get('input_rules') or {}
    limit = rules.get('max_body_bytes_limit') or 0
    contracts = load('infra', 'model-serving', 'contracts.yaml')['models']
    if rules.get('encoding') != 'identity' or not rules.get('invisible_pattern'):
        errors.append('(7) the input rules refuse every encoding but identity and name the invisible characters')
    for name, a in apis.items():
        i = a.get('input') or {}
        path = os.path.join(GATEWAY_ROOT, 'schemas', str(i.get('schema')))
        if not os.path.exists(path):
            errors.append(f'(7) {name}: names no schema in the root, so its requests are unchecked')
            continue
        schema = json.load(open(path, encoding='utf-8'))
        if schema.get('additionalProperties') is not False:
            errors.append(f'(7) {name}: its schema is open, so an unknown field would pass')
        if i.get('content_types') != ['application/json']:
            errors.append(f'(7) {name}: admits only application/json')
        if not isinstance(i.get('max_body_bytes'), int) or not 0 < i['max_body_bytes'] <= limit:
            errors.append(f'(7) {name}: its body limit must be positive and within what validate-content checks')
        if not isinstance(i.get('max_depth'), int) or i['max_depth'] < 1:
            errors.append(f'(7) {name}: sets no nesting depth')
        if a.get('unit') == 'tokens' and not isinstance(i.get('max_prompt_chars'), int):
            errors.append(f'(7) {name}: a generative API bounds its text')
        if 'max_tokens' in (schema.get('properties') or {}):
            top = schema['properties']['max_tokens'].get('maximum')
            if 'max_tokens' not in schema.get('required', []) or top != i.get('max_output_tokens'):
                errors.append(f'(7) {name}: every request names max_tokens, capped at the register ceiling {i.get("max_output_tokens")}')
        elif a.get('unit') == 'tokens' and name.endswith('chat'):
            errors.append(f'(7) {name}: a chat API caps each request\'s output tokens')
        if a.get('unit') == 'calls':
            c = contracts.get(i.get('contract') or '')
            if not c or c.get('api') != name or c.get('input', {}).get('formats') is None:
                errors.append(f'(7) {name}: names no model contract the transformer checks images against')
            else:
                enum = schema['properties']['inputs']['items']['properties']['parameters']['properties']['content_type']['enum']
                if sorted(enum) != sorted(c['input']['formats']):
                    errors.append(f'(7) {name}: the schema admits {sorted(enum)}, but the contract {sorted(c["input"]["formats"])}')
    for marker in ('validate-content', 'unspecified-content-type-action="prevent"', 'size-exceeded-action="prevent"', 'Content-Encoding'):
        if marker not in pol:
            errors.append(f'(7) the model policy lacks {marker}')
    return errors


def check_extraction(reg, apis, callers, classes, pol):
    """Rule (8), AI-8.1.2."""
    errors = []
    x = reg.get('extraction') or {}
    contracts = load('infra', 'model-serving', 'contracts.yaml')['models']
    transformer = open(os.path.join(ROOT, 'infra', 'model-serving', 'transformer.py'), encoding='utf-8').read()
    for api in x.get('apis') or []:
        if api not in apis or apis[api].get('catalog_id') is not None:
            errors.append(f'(8) {api}: extraction scoring applies to a model KESTREL owns behind the gateway')
            continue
        if not any(c.get('api') == api for c in contracts.values()):
            errors.append(f'(8) {api}: no model contract marks its responses')
        for c in callers:
            if api in (c.get('apis') or []):
                life = (x.get('lifetime_calls') or {}).get(c.get('class'))
                day = ((classes.get(c.get('class')) or {}).get('per_workload') or {}).get('calls_per_day', 0)
                if not isinstance(life, int) or life < 30 * day:
                    errors.append(f"(8) {c['principal']}: its class needs a finite lifetime budget of at least 30 days of its daily quota")
    if not (0 < x.get('reduce_at', 0) < x.get('throttle_at', 0) < x.get('suspend_at', 0) <= 100):
        errors.append('(8) the thresholds rise from reduce to throttle to suspend, as percentages')
    if not (isinstance(x.get('min_calls'), int) and x['min_calls'] > 0) or x.get('suspend_seconds', 0) < x.get('window_seconds', 1):
        errors.append('(8) a score needs a minimum call count, and a suspension lasts at least its window')
    if x.get('detail_levels') != ['full', 'reduced'] or x.get('default_detail') != 'full':
        errors.append('(8) the detail levels are full and reduced, and full is the default')
    for k in ('cell', 'boundary', 'version'):
        h = (x.get('headers') or {}).get(k)
        if not h or f"'{h}'" not in transformer:
            errors.append(f'(8) the {k} header {h} is not the one the transformer sets')
    for marker in ('renewal-period="0"', 'extraction-suspended', 'exists-action="delete"'):
        if marker not in pol:
            errors.append(f'(8) the model policy lacks {marker}')
    return errors


if __name__ == '__main__':
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    print(f"AI gateway: {len(reg['apis'])} model APIs and {len(reg['callers'])} principals in {len(reg['classes'])} classes, "
          f"each limited per principal, none above a quarter of capacity, and {len(reg['blocking']['blocked'])} durable blocks")
