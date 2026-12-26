"""Check KESTREL's AI agent identity register. ID-3.3.1 to ID-3.3.9.

The rules:
  (1) Every use case in the inventory is an agent or listed as not one, once. Each agent's
      use case is approved, names its application and model, and the non-person entity
      inventory lists the agent with the same owner and use case. ID-3.3.1.
  (2) Each agent's base identity is in the inventory: an AKS workload identity in its
      application's namespace, or an application identity, never a person or a shared
      account, and a workload identity sits in the agent's own namespace. Its AI gateway principal is admitted for its application, as an agent when
      it acts for a person. Its registration review falls due within the maximum.
  (3) An acting agent's tools are exactly the actions its tasks authorize, every tool comes
      from one of its providers, and every requester bundle approves its actions in the
      entitlement catalog. ID-3.3.4.
  (4) Every provider is inside the boundary, approved, unexpired within the maximum, and
      its declared catalog hashes to the recorded value and carries no scan finding. The
      coding agent configures no Model Context Protocol server. ID-3.3.3 and ID-3.3.5.
  (5) Every agent's task credential is held outside the model, grants nothing standing,
      lives no longer than its session unless revoked at session end, and matches the
      lifetime its issuer sets. ID-3.3.2.
  (6) Delegation ends at the registered depth, which the kill switch's sub-agent
      detection uses. ID-3.3.6.
  (7) Every acting agent has a high-risk action whose approver is a requester bundle that
      approves it, and every enforcing file holds its text. ID-3.3.7.
  (8) Every acting agent's session ends within the AMP's limit, is suspended below the
      kill switch's denial signal, resumes from suspension only on an ISSO, and is enforced
      by code that runs the session guard. The detections exist. ID-3.3.8.
  (9) Every agent has a composition review. One holding all three legs is an AO
      acceptance requested or granted in the risk acceptance register, with enforcement
      outside the model, and one that does not is approved. An agent whose acceptance the
      AO refused is held out of production, citing the refusal's date and a record that
      exists. One whose base identity sits in a production cluster runs there only on a
      granted acceptance whose scope names production. Otherwise its review holds it out
      of production at zero replicas, with a record that exists (ASR-2030-01-F09,
      POAM-2030-029). ID-3.3.9.
  (10) The rightsizing script exists, and the AMP carries the register. ID-3.3.4.

Run from the repository root: python infra/identity/check_agents.py [register]
"""
import datetime as dt, json, os, re, sys, tomllib

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'agent-tools'))
import catalog  # noqa: E402


def read(*p):
    return open(os.path.join(ROOT, *p), encoding='utf-8').read().replace('\r\n', '\n')


def ctx():
    y = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
    return {
        'use_cases': y('tools', 'ai', 'use-cases.yaml'),
        'workloads': y('infra', 'identity', 'workloads.yaml'),
        'apps': y('infra', 'inventory', 'applications.yaml')['applications'],
        'aliases': y('infra', 'inventory', 'deployments.yaml').get('aliases') or {},
        'gateway': y('infra', 'network', 'ai-gateway.yaml'),
        'contracts': y('infra', 'agent-tools', 'contracts.yaml'),
        'coding_policy': json.loads(read('infra', 'policy', 'coding-agent', 'data.json'))['coding_agent'],
        'coding_config': tomllib.loads(read('infra', 'coding-agent', 'config.toml')),
        'coding_creds': y('infra', 'coding-agent', 'credentials.yaml'),
        'entitlements': y('infra', 'identity', 'entitlements.yaml'),
        'kill_switch': y('tools', 'ai', 'kill-switch.yaml'),
        'kill_detections': y('infra', 'splunk', 'detections', 'ai-kill-switch.yaml'),
        'acceptances': y('tools', 'risk', 'acceptances.yaml')['acceptances'],
        'amp': read('tools', 'github', 'wiki', 'Account-Management-Plan.md'),
        'clock': dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of']),
    }


def as_date(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def check(reg, c=None):
    c = c or ctx()
    errors = []
    clock, maxd = c['clock'], int(reg['review_max_days'])
    agents = {a['id']: a for a in reg['agents']}
    acting = [a for a in reg['agents'] if a['acts_for'] == 'person']
    ucs = {u['id']: u for u in c['use_cases']['use_cases']}

    # (1)
    seen = [a['use_case'] for a in reg['agents']] + [n['use_case'] for n in reg.get('not_agents') or []]
    for uid in sorted(set(ucs) - set(seen)):
        errors.append(f'(1) {uid} is neither registered as an agent nor listed as not one')
    for uid in sorted({u for u in seen if seen.count(u) > 1}):
        errors.append(f'(1) {uid} is listed more than once')
    inv_agents = {x['name']: x for x in c['workloads'].get('agents') or []}
    for a in reg['agents']:
        u = ucs.get(a['use_case'])
        if not u or u.get('status') != 'approved':
            errors.append(f"(1) {a['id']}: its use case {a['use_case']} is not approved")
        elif a['model'] not in u['models']:
            errors.append(f"(1) {a['id']}: its use case runs on {u['models']}, not {a['model']}")
        app = c['apps'].get(a['application'])
        if not app or app.get('ai_use_case') != a['use_case']:
            errors.append(f"(1) {a['id']}: application {a['application']} is not the inventory record of {a['use_case']}")
        x = inv_agents.get(a['id'])
        if not x or x.get('owner') != a['owner'] or x.get('use_case') != a['use_case']:
            errors.append(f"(1) {a['id']}: the non-person entity inventory must list the agent with the same owner and use case")
        if a.get('acts_for') == 'person' and u and u['criteria'].get('acts') == 'none':
            errors.append(f"(1) {a['id']}: acts for a person, but its use case takes no action")
    for name in sorted(set(inv_agents) - set(agents)):
        errors.append(f'(1) {name}: the inventory lists an agent the register does not hold')

    # (2)
    wl = {w['name']: w for w in c['workloads']['identities']}
    appids = {x['name'] for x in c['workloads'].get('application_identities') or []}
    callers = {(x['application'], x['principal']): x['class'] for x in c['gateway']['callers']}
    for a in reg['agents']:
        ident = a['identity']
        if ident.get('workload'):
            w = wl.get(ident['workload'])
            ns_app = c['aliases'].get((w or {}).get('namespace'), (w or {}).get('namespace'))
            if not w or w['mechanism'] != 'aks-workload-identity' or w.get('owner') != a['owner'] or ns_app != a['application']:
                errors.append(f"(2) {a['id']}: base identity {ident['workload']} must be an AKS workload identity its owner holds in its own application's namespace")
        elif ident.get('application_identity') not in appids:
            errors.append(f"(2) {a['id']}: names no base identity the inventory holds")
        cls = callers.get((a['application'], ident.get('gateway_principal')))
        if cls is None or (a['acts_for'] == 'person' and cls != 'agent'):
            errors.append(f"(2) {a['id']}: the AI gateway must admit {ident.get('gateway_principal')} for {a['application']}"
                          + (' in the agent class' if a['acts_for'] == 'person' else ''))
        due = as_date(a.get('review_due'))
        if not due or not clock < due <= clock + dt.timedelta(days=maxd):
            errors.append(f"(2) {a['id']}: its review falls due after the clock and within {maxd} days")

    # (3)
    tasks = c['contracts']['tasks']
    bundles = {b['id']: b for b in c['entitlements']['bundles']} if 'bundles' in c['entitlements'] else {}
    providers = {p['id']: p for p in reg['providers']}
    cats = {}
    for pid, p in providers.items():
        try:
            cats[pid] = catalog.build(p, ROOT)
        except (OSError, KeyError, ValueError) as e:
            errors.append(f'(4) {pid}: its catalog cannot be built: {e}')
    for a in acting:
        if a['id'] == 'planning-agent':
            want = {t for k in a['tasks'] if k in tasks for t in tasks[k]['actions']}
            if set(a['tasks']) - set(tasks):
                errors.append(f"(3) {a['id']}: tasks {sorted(set(a['tasks']) - set(tasks))} are not in the action contracts")
        else:
            want = set(c['coding_policy']['action_kinds'])
        if set(a['tools']) != want:
            errors.append(f"(3) {a['id']}: tools must be exactly what its tasks authorize, {sorted(want)}")
        offered = {t for pid in a['providers'] for t in (cats.get(pid) or {}).get('tools', {})}
        for t in sorted(set(a['tools']) - offered):
            errors.append(f"(3) {a['id']}: {t} comes from none of its providers")
        for b in a['requesters']:
            ok = any(x.get('use_case') == a['use_case'] for x in (bundles.get(b) or {}).get('agent_approvals') or [])
            if not ok:
                errors.append(f"(3) {a['id']}: requester bundle {b} does not approve {a['use_case']}'s actions in the entitlement catalog")
    for a in reg['agents']:
        if a['acts_for'] != 'person' and (a['tools'] or a['providers']):
            errors.append(f"(3) {a['id']}: acts for no person, so it may hold no tools")

    # (4)
    marks = catalog.markers(reg, ROOT)
    for pid, p in providers.items():
        for problem in catalog.verify(reg, pid, clock, ROOT):
            errors.append(f'(4) {problem}')
        exp = as_date(p.get('expires'))
        if exp and exp > clock + dt.timedelta(days=maxd):
            errors.append(f'(4) {pid}: its approval runs past the {maxd}-day maximum')
        if pid in cats and reg['scan'].get('refuse_other_tools'):
            for f in catalog.scan(cats[pid], marks, catalog.other_tools(reg, pid, ROOT)):
                errors.append(f'(4) {pid}: {f}')
    if 'mcp' in c['coding_config']:
        errors.append('(4) the coding agent configures a Model Context Protocol server, which no provider entry admits')

    # (5)
    cr = reg['credentials']
    gitlab = next((x for x in c['coding_creds']['credentials'] if x['id'] == 'gitlab-session'), {})
    for a in reg['agents']:
        x = cr.get(a['id'])
        if not x:
            errors.append(f"(5) {a['id']}: has no task credential entry")
            continue
        if x.get('standing_grants') != 'none':
            errors.append(f"(5) {a['id']}: holds standing grants")
        if re.search(r'\b(prompt|context|model memory)\b', str(x.get('held_in', '')), re.I):
            errors.append(f"(5) {a['id']}: its credential must be held outside the model's context")
        limit = int(reg['sessions'].get(a['id'], {}).get('max_minutes', 0)) * 60
        revoked = a['id'] == 'coding-agent' and bool((gitlab.get('revoked') or {}).get('session_end'))
        if limit and x['lifetime_seconds'] > limit and not revoked:
            errors.append(f"(5) {a['id']}: its credential outlives the session and is not revoked at its end")
    if cr.get('planning-agent', {}).get('lifetime_seconds') != c['contracts']['integrity']['valid_seconds']:
        errors.append("(5) planning-agent: the credential's lifetime must be the signed request's validity in the action contracts")
    if cr.get('coding-agent', {}).get('lifetime_seconds') != gitlab.get('lifetime_minutes', 0) * 60:
        errors.append("(5) coding-agent: the credential's lifetime must be the GitLab session token's")

    # (6)
    depth = reg['delegation']['max_depth']
    det = next((d for d in c['kill_detections']['detections'] if d['name'] == 'AI agent started an unexpected sub-agent'), None)
    if depth != 2 or not det or f'hops > {depth}' not in det['search']:
        errors.append(f'(6) delegation ends at the person and the agent, depth 2, which the sub-agent detection must use')
    for a in reg['agents']:
        if a['id'] not in reg['delegation']:
            errors.append(f"(6) {a['id']}: names no delegation binding")

    # (7)
    hra = reg['high_risk_actions']
    for a in acting:
        mine = [h for h in hra if h['agent'] == a['id']]
        if not any(h['approver'] in a['requesters'] for h in mine):
            errors.append(f"(7) {a['id']}: no high-risk action waits for one of its requester bundles")
    for h in hra:
        if h['approver'] not in agents.get(h['agent'], {}).get('requesters', []) and not str(h['approver']).startswith('none'):
            errors.append(f"(7) {h['agent']}: {h['approver']} is not a bundle that requests and approves it")
        f = h['enforced_by']
        path = os.path.join(ROOT, f['file'])
        if not os.path.isfile(path) or f['text'] not in read(f['file']):
            errors.append(f"(7) {h['agent']}: {f['file']} does not hold {f['text']!r}")

    # (8)
    s = reg['sessions']
    denials = next((sig for sig in c['kill_switch']['containment']['signals'] if 'denied' in sig['signal']), {})
    kill_at = int(re.match(r'\D*(\d+)', str(denials.get('signal', 'Five'))).group(1)) if re.match(r'\D*(\d+)', str(denials.get('signal', ''))) else 5
    amp_limit = re.search(r'\*\*AI agent sessions\.\*\* Each agent task runs in a session lasting no more than (\d+) minutes', c['amp'])
    for a in acting:
        x = s.get(a['id'])
        if not x:
            errors.append(f"(8) {a['id']}: has no session limits")
            continue
        if not amp_limit or not 0 < x['max_minutes'] <= int(amp_limit.group(1)):
            errors.append(f"(8) {a['id']}: its session must end within the AMP Section 7 limit")
        if not 0 < x['suspend_after_denials'] < kill_at:
            errors.append(f"(8) {a['id']}: suspends at fewer denials than the kill switch's {kill_at}")
        if set(x['resume'].get('suspended', [])) != {'isso'} or not x['resume'].get('timed-out'):
            errors.append(f"(8) {a['id']}: a suspended session resumes only on an ISSO, and a timed-out one on its person")
        f = x['enforced_by']
        if not os.path.isfile(os.path.join(ROOT, f)) or 'SessionGuard' not in read(f) and 'registered_guard' not in read(f):
            errors.append(f"(8) {a['id']}: {f} must run the session guard")
    if not os.path.isfile(os.path.join(ROOT, s['detections'])):
        errors.append(f"(8) {s['detections']} does not exist")

    # (9)
    acc = {e['id']: e for e in c['acceptances']}
    comp = {x['agent']: x for x in reg['composition']}
    for a in reg['agents']:
        x = comp.get(a['id'])
        if not x:
            errors.append(f"(9) {a['id']}: has no composition review")
            continue
        legs = all(x[k]['holds'] for k in ('untrusted', 'sensitive', 'outbound'))
        if legs:
            e = acc.get(x.get('acceptance'))
            held = x.get('held_from_production') or {}
            if e and e.get('status') == 'refused':
                if str(held.get('since')) != str(e.get('decided')) or not held.get('record') or not os.path.isfile(os.path.join(ROOT, held['record'])):
                    errors.append(f"(9) {a['id']}: the AO refused its acceptance, so it is held out of production from the refusal, with the record")
            elif x.get('decision') != 'ao-acceptance' or not e or e.get('granted_by') != 'AO' or e.get('status') not in ('requested', 'granted'):
                errors.append(f"(9) {a['id']}: holds all three legs, so it needs the AO's acceptance, requested or granted in the register")
            if not any(os.path.isfile(os.path.join(ROOT, m['file'])) for m in x.get('enforcement') or []):
                errors.append(f"(9) {a['id']}: an accepted combination needs enforcement outside the model")
            # A requested acceptance, or one granted for development and test, never covers
            # production, so the production workload stays at zero replicas.
            w = wl.get(a['identity'].get('workload')) or {}
            covered = e and e.get('status') == 'granted' and 'production' in (e.get('scope') or [])
            if w.get('cluster') == 'prod' and not covered and (
                    held.get('replicas') != 0 or not as_date(held.get('since'))
                    or not held.get('record') or not os.path.isfile(os.path.join(ROOT, held['record']))):
                errors.append(f"(9) {a['id']}: holds all three legs in a production namespace with no granted acceptance that covers production, so its review holds it at zero replicas there, with the date and the record")
        elif x.get('decision') != 'approved':
            errors.append(f"(9) {a['id']}: holds fewer than three legs, so its review approves it")
        for m in x.get('enforcement') or []:
            if not os.path.isfile(os.path.join(ROOT, m['file'])):
                errors.append(f"(9) {a['id']}: {m['file']} does not exist")

    # (10)
    if not os.path.isfile(os.path.join(ROOT, reg['rightsizing']['script'])):
        errors.append(f"(10) {reg['rightsizing']['script']} does not exist")
    if 'infra/identity/agents.yaml' not in c['amp']:
        errors.append('(10) AMP Section 4 must link the agent register')
    return errors


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'agents.yaml')
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    errors = check(reg)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"{len(reg['agents'])} AI agents registered, {len(reg['providers'])} tool providers approved and unchanged, "
          f"and every three-leg scope taken to the government AO")
