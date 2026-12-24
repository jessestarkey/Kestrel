"""Check KESTREL's Contrast instrumentation. AP-3.2.2, AP-5.9.1, and AP-5.9.2.

The rules, from ASP Sections 5 and 6:
  (1) Every DAST target with a crawled URL and every API security test target is an
      instrumented application's stage entry, or is listed as not instrumented with a
      reason. AP-3.2.2.
  (2) Every first-party application the edge publishes has a production entry, since
      RASP instruments every internet-reachable application. AP-5.9.1.
  (3) Each application's runtime is one the operator injects into, or one the register
      records as a gap. Each entry's namespace exists in the approved flow map, unless it
      is pending with its task.
  (4) A stage agent assesses and never protects, a production agent protects and never
      assesses, and the production failure mode is decided. The rendered resources match
      the register, so interactive testing never reaches production.
  (5) The agents report only to the TeamServer inside KESTREL, over the flow the rule
      base admits, from every instrumented namespace.
  (6) No release image definition installs a Contrast agent, so the agent is never in a
      release artifact.
  (7) The protection policy gives every class a treatment, matches the ASP's RASP table,
      covers every production application, and holds each promotion and deviation to its
      approval. AP-5.9.2.

Run from the repository root: python infra/kubernetes/contrast/check.py
"""
import datetime as dt, glob, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import render  # noqa: E402


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def ctx():
    return {
        'dast': y('infra', 'pipeline', 'dast.yaml'),
        'api': y('infra', 'pipeline', 'api-tests.yaml'),
        'waf': y('infra', 'network', 'waf.yaml'),
        'flows': y('infra', 'network', 'flows.yaml'),
        'rulebase': y('infra', 'network', 'rulebase.yaml'),
        'asp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md'), encoding='utf-8').read(),
        'clock': dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']),
        'images': image_definitions(),
    }


def image_definitions():
    """{path: text} of every image definition and dependency manifest a release builds from."""
    out = {}
    for pat in ('**/Dockerfile*', '**/Containerfile*', '**/requirements*.txt', '**/package.json', '**/pom.xml'):
        for p in glob.glob(os.path.join(ROOT, 'infra', pat), recursive=True):
            out[os.path.relpath(p, ROOT)] = open(p, encoding='utf-8', errors='replace').read()
    return out


def as_date(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def check(reg, policy, c=None):
    c = c or ctx()
    errors = []
    apps = {a['application']: a for a in reg['applications']}
    skip = reg.get('not_instrumented') or {}

    # (1)
    staged = {n for n, a in apps.items() if a.get('stage')}
    for t in c['dast']['targets']:
        if 'url' in t and t['application'] not in staged and t['application'] not in skip:
            errors.append(f"(1) DAST target {t['application']} has no stage agent and no reason")
    for t in c['api']['apis']:
        app = (reg.get('api_tests') or {}).get(t['api'])
        if t['api'] in skip:
            continue
        if not app or app not in staged:
            errors.append(f"(1) API test target {t['api']} has no stage agent and no reason")
    for name in skip:
        if not str(skip[name]).strip():
            errors.append(f'(1) {name} is not instrumented without a reason')

    # (2)
    products = set(c['dast'].get('not_scanned') or {}) | set(skip)
    for name in c['waf']['applications']:
        if name not in products and not (apps.get(name) or {}).get('prod'):
            errors.append(f'(2) edge application {name} has no production agent')

    # (3)
    injected, gaps = reg['runtimes']['injected'], reg['runtimes']['not_injected']
    spokes = c['flows']['spokes']
    for n, a in apps.items():
        if a['runtime'] not in injected and a['runtime'] not in gaps:
            errors.append(f"(3) {n}: runtime {a['runtime']} is neither injected nor recorded as a gap")
        for env in ('stage', 'prod'):
            p = a.get(env)
            if not p:
                continue
            if p.get('pending'):
                if not re.match(r'[A-Z][A-Z0-9]+-\d+, ', p['pending']):
                    errors.append(f'(3) {n} {env}: a pending entry names its task')
                continue
            names = [x['name'] for x in (spokes.get(p['cluster']) or {}).get('apps') or []]
            if p['namespace'] not in names:
                errors.append(f"(3) {n} {env}: namespace {p['namespace']} is not in {p['cluster']}'s flow map")
            if not os.path.exists(os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces', p['cluster'], f"{p['namespace']}.yaml")):
                errors.append(f"(3) {n} {env}: no namespace manifest for {p['cluster']}/{p['namespace']}")

    # (4)
    st, pr = reg['environments']['stage'], reg['environments']['prod']
    if not st.get('assess') or st.get('protect') or st.get('server_environment') == 'PRODUCTION':
        errors.append('(4) a stage agent assesses, never protects, and does not report as production')
    if pr.get('assess') or not pr.get('protect') or pr.get('server_environment') != 'PRODUCTION':
        errors.append('(4) a production agent protects, never assesses, and reports as production')
    if pr.get('failure_mode') not in ('open', 'closed'):
        errors.append('(4) the production failure mode is decided, open or closed')
    files = render.render(reg, policy)
    for name, text in files.items():
        if not os.path.exists(os.path.join(HERE, 'manifests', name)) or open(os.path.join(HERE, 'manifests', name), encoding='utf-8', newline='').read() != text:
            errors.append(f'(4) manifests/{name} is stale, run render.py')
        for d in yaml.safe_load_all(text):
            if d['kind'] != 'AgentConfiguration':
                continue
            conf = yaml.safe_load(d['spec']['yaml'])
            prod = d['metadata']['name'].endswith('-prod')
            if prod and (conf['assess']['enable'] or not conf['protect']['enable']):
                errors.append(f"(4) {name} {d['metadata']['namespace']}: a production agent assesses or does not protect")
            if not prod and (conf['protect']['enable'] or not conf['assess']['enable']):
                errors.append(f"(4) {name} {d['metadata']['namespace']}: a stage agent protects or does not assess")

    # (5)
    srv = reg['server']
    if 'contrastsecurity.com' in srv['url'] or not srv['url'].startswith('https://') or not srv['url'].split('/')[2].endswith('.kestrel.mil'):
        errors.append('(5) the agents report only to the TeamServer inside KESTREL')
    port = srv['port']
    svc = next((k for k, v in c['rulebase']['services'].items() if f"{v['protocol']}/{v['port']}" == port), None)
    rule = next((r for r in c['rulebase']['rules'] if r['action'] == 'allow' and srv['flow'] in r['flows']
                 and srv['segment'] in r['destination'] and svc and svc in (r.get('services') or [])), None)
    if not rule:
        errors.append(f"(5) the rule base's {srv['flow']} rule does not admit the agents on {port}")
    pname = next((k for k, v in c['flows']['ports'].items() if v == [port]), None)
    for n, a in apps.items():
        for env in ('stage', 'prod'):
            p = a.get(env)
            if not p or p.get('pending'):
                continue
            app = next((x for x in (spokes.get(p['cluster']) or {}).get('apps') or [] if x['name'] == p['namespace']), {})
            if not any(e['to'] == srv['segment'] and pname in e['ports'] for e in app.get('egress') or []):
                errors.append(f"(5) {p['cluster']}/{p['namespace']}: the flow map does not let the agent reach the TeamServer")

    # (6)
    for path, text in c['images'].items():
        if re.search(r'contrast[-_ ]?(agent|security)|contrast-go|node_contrast|@contrast/agent', text, re.I):
            errors.append(f'(6) {path} installs a Contrast agent, which would put it in the release artifact')

    # (7)
    treatments = {'block', 'monitor', 'off'}
    rows = {}
    for label, t in (('Blocked', 'block'), ('Logged and reported', 'monitor'), ('Suppressed', 'off')):
        m = re.search(rf'^\| {label} \| ([^|]+) \|', c['asp'], re.M)
        rows[t] = m.group(1).lower() if m else ''
    for cl in policy['classes']:
        if cl.get('treatment') not in treatments or not cl.get('rules'):
            errors.append(f"(7) class {cl['name']} has no treatment or no rules")
            continue
        words = cl['name'].lower().replace(' and ', ' ').split()
        if not all(w in rows[cl['treatment']] for w in words if len(w) > 3):
            errors.append(f"(7) the ASP's RASP table does not list {cl['name']} under its treatment, {cl['treatment']}")
    if policy.get('suppressed') and 'None today' in rows['off']:
        errors.append('(7) the policy suppresses rules the ASP says are not suppressed')
    prod_apps = {n for n, a in apps.items() if a.get('prod')}
    if set(policy['applications']) != prod_apps:
        errors.append(f"(7) the policy's applications must be the production agents, {sorted(prod_apps)}")
    for n, m in policy['applications'].items():
        if (m or {}).get('mode') not in ('monitor', 'blocking') or not m.get('since'):
            errors.append(f'(7) {n}: mode is monitor or blocking, with the date it began')
            continue
        since = as_date(m['since'])
        if since and since > c['clock']:
            errors.append(f'(7) {n}: its mode began after the clock')
        if m['mode'] == 'blocking':
            began = as_date(m.get('monitor_began'))
            if not m.get('approval') or not began or not since or (since - began).days < policy['promotion']['monitor_days']:
                errors.append(f"(7) {n}: promotion to blocking needs {policy['promotion']['monitor_days']} days in monitor mode and the Security Team's approval")
    known = {r for cl in policy['classes'] for r in cl['rules']}
    for d in policy.get('deviations') or []:
        if d.get('application') not in prod_apps or d.get('rule') not in known or d.get('treatment') not in treatments \
                or not all(d.get(k) for k in ('id', 'reason', 'approval', 'approved', 'expires', 'owner')):
            errors.append(f'(7) a deviation names a production application, a known rule, a treatment, an ID, its reason, '
                          f'its approval and date, an owner, and an end date: {d}')
        elif d['application'] not in c['asp']:
            errors.append(f"(7) the ASP does not record {d['application']}'s deviation")
    return errors


def main():
    reg, policy = render.load('contrast.yaml'), render.load('protect-policy.yaml')
    errors = check(reg, policy)
    for e in errors:
        print(f'FAIL: {e}')
    if errors:
        sys.exit(1)
    apps = reg['applications']
    print(f"Contrast: {sum(1 for a in apps if a.get('stage') and not a['stage'].get('pending'))} stage agents, "
          f"{sum(1 for a in apps if a.get('prod'))} production agents, {len(reg.get('not_instrumented') or {})} targets not instrumented with a reason, "
          f"and {len(policy['classes'])} protection classes matching the ASP")


if __name__ == '__main__':
    main()
