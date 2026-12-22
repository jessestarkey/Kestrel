"""Check the AI gateway's register, its root, and the firewall rules that lead to it.
AI-8.2.1 and AI-8.2.2, under AISP Section 7.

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
    return errors


if __name__ == '__main__':
    errs = check()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    reg = yaml.safe_load(open(REG, encoding='utf-8'))
    print(f"AI gateway: {len(reg['apis'])} model APIs and {len(reg['callers'])} principals in {len(reg['classes'])} classes, "
          f"each limited per principal, none above a quarter of capacity, and {len(reg['blocking']['blocked'])} durable blocks")
