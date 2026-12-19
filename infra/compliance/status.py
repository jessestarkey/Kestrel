"""Take every compliance evaluation into one status store, and alert on change. CO-1.2.1 and CO-1.2.2.

The configuration drift job runs this each hour on the key import host, as its last
step (infra/ansible/verify-configuration-drift.yml). It reads each evaluation's machine-readable result, in the
formats schedule.yaml names, and keeps one entry per asset and baseline in the store:
the time of the last result, and each rule's status, severity, and the time it first
failed. It then writes one JSON line per event for Splunk:

  status     one per asset and baseline, with its pass and fail counts and staleness
  alert      a rule that passed and now fails, or a rule failing on its first evaluation,
             routed to the asset's owning team (CO-1.2.2)
  resolved   a rule that failed and now passes
  stale      an inventory asset with no result inside its surface's window (CO-1.2.1)

A rule that keeps failing raises no new alert, so a long-accepted deviation does not
bury the one that changed. Fleet alerts carry automated_correction false, since nothing
corrects fleet equipment outside a maintenance window.

Usage: python infra/compliance/status.py OUT --store F --inventory F --now ISO
       [--arf F|DIR ...] [--cklb F|DIR ...] [--policy-states F] [--kube-bench CLUSTER=F ...] [--manual F ...]
"""
import argparse, datetime as dt, fnmatch, gzip, json, os, sys
import xml.etree.ElementTree as ET

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
X = '{http://checklists.nist.gov/xccdf/1.2}'
# XCCDF results that decide a rule. Every other result (notapplicable, notchecked,
# notselected, informational, unknown) leaves the rule unevaluated.
XCCDF = {'pass': 'pass', 'fixed': 'pass', 'fail': 'fail', 'error': 'error'}
CKLB = {'not_a_finding': 'pass', 'open': 'fail'}
KUBE = {'PASS': 'pass', 'FAIL': 'fail'}
POLICY = {'compliant': 'pass', 'noncompliant': 'fail'}


def schedule():
    return yaml.safe_load(open(os.path.join(HERE, 'schedule.yaml'), encoding='utf-8'))


def stamp(t):
    """An ISO time as an aware UTC datetime."""
    t = dt.datetime.fromisoformat(str(t).replace('Z', '+00:00'))
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def iso(t):
    """A UTC time in the form Splunk's props for this sourcetype parse."""
    return t.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def from_arf(path, surface='hosts'):
    """One evaluation per XCCDF TestResult in an ARF or XCCDF results file."""
    raw = gzip.open(path).read() if path.endswith('.gz') else open(path, 'rb').read()
    out = []
    for tr in ET.fromstring(raw).iter(X + 'TestResult'):
        target = tr.findtext(X + 'target') or '?'
        bench = tr.find(X + 'benchmark')
        profile = tr.find(X + 'profile')
        base = (profile.get('idref') if profile is not None else None) or (bench.get('id') if bench is not None else tr.get('id'))
        rules = {}
        for rr in tr.iter(X + 'rule-result'):
            s = XCCDF.get(rr.findtext(X + 'result'))
            if s:
                rules[rr.get('idref')] = {'status': s, 'severity': rr.get('severity', 'medium')}
        out.append({'surface': surface, 'asset': target, 'baseline': f"{base} {tr.get('version', '')}".strip(),
                    'time': tr.get('end-time') or tr.get('start-time'), 'rules': rules})
    return out


def from_cklb(path, surface='hosts'):
    d = json.load(open(path, encoding='utf-8'))
    asset = d['target_data'].get('host_name') or d['target_data'].get('fqdn')
    out = []
    for s in d['stigs']:
        rules = {r['group_id']: {'status': CKLB[r['status']], 'severity': r.get('severity', 'medium')} for r in s['rules'] if r['status'] in CKLB}
        times = [r['updatedAt'] for r in s['rules'] if r.get('updatedAt')]
        rel = s.get('release_info', '').split()[1] if s.get('release_info', '').startswith('Release:') else '?'
        out.append({'surface': surface, 'asset': asset, 'baseline': f"{s['stig_id']} V{s['version']}R{rel}", 'time': max(times) if times else None, 'rules': rules})
    return out


def from_policy_states(path, now, surface='cloud'):
    by = {}
    for row in json.load(open(path, encoding='utf-8')):
        s = POLICY.get(str(row.get('complianceState', '')).lower())
        if not s:
            continue
        asset = row['resourceId'].rstrip('/').split('/')[-1]
        e = by.setdefault(asset, {'surface': surface, 'asset': asset, 'baseline': 'azure-policy ' + row['policyAssignmentId'].split('/')[-1], 'time': row.get('timestamp') or now, 'rules': {}})
        e['rules'][row['policyDefinitionId'].split('/')[-1]] = {'status': s, 'severity': 'medium'}
        # Policy states are evaluated one by one, so the asset's result is as new as its newest state.
        if row.get('timestamp') and stamp(row['timestamp']) > stamp(e['time']):
            e['time'] = row['timestamp']
    return list(by.values())


def from_kube_bench(spec, now, surface='containers'):
    """kube-bench --json, as one benchmark's controls or a list of them."""
    cluster, path = spec.split('=', 1)
    d = json.load(open(path, encoding='utf-8'))
    controls = d.get('Controls') if isinstance(d, dict) and 'Controls' in d else (d if isinstance(d, list) else [d])
    out = []
    for c in controls:
        rules = {}
        for g in c.get('tests') or []:
            for r in g.get('results') or []:
                if r.get('status') in KUBE:
                    rules[r['test_number']] = {'status': KUBE[r['status']], 'severity': 'medium'}
        out.append({'surface': surface, 'asset': cluster, 'baseline': f"cis-kubernetes {c.get('version', '')} {c.get('node_type', '')}".strip(),
                    'time': now, 'rules': rules})
    return out


def from_manual(path, surface='fleet'):
    d = json.load(open(path, encoding='utf-8'))
    return [{'surface': surface, **e} for e in (d if isinstance(d, list) else [d])]


def matches(asset, sel):
    t, c = str(asset.get('type', '')), asset.get('class') or asset.get('asset_type')
    return any(fnmatch.fnmatch(t, p) for p in sel.get('types', [])) or c in sel.get('classes', [])


def short(name):
    return str(name).split('.')[0].lower()


def run(evaluations, store, inventory, now):
    sch = schedule()
    surfaces = {s['id']: s for s in sch['surfaces']}
    owners = {short(a['name']): a.get('owner_team') for a in inventory}
    events = []
    for ev in evaluations:
        key = f"{short(ev['asset'])}|{ev['baseline']}"
        prev = store.setdefault(key, {'surface': ev['surface'], 'asset': short(ev['asset']), 'baseline': ev['baseline'], 'last': None, 'rules': {}})
        t = stamp(ev['time'] or now)
        if prev['last'] and stamp(prev['last']) >= t:
            continue  # an older or repeated result changes nothing
        owner = owners.get(short(ev['asset'])) or surfaces[ev['surface']]['owner']
        for rule, r in sorted(ev['rules'].items()):
            old = prev['rules'].get(rule)
            base = {'asset': prev['asset'], 'baseline': ev['baseline'], 'surface': ev['surface'], 'rule': rule, 'severity': r['severity'],
                    'owner_team': owner, 'time': iso(t)}
            if r['status'] == 'fail':
                if old is None or old['status'] == 'pass':
                    why = 'new-rule-fails' if old is None else 'passed-now-fails'
                    alert = dict(base, kind='alert', transition=why)
                    if surfaces[ev['surface']].get('automated_correction') is False:
                        alert['automated_correction'] = False
                    events.append(alert)
                first = old['first_failed'] if old and old['status'] == 'fail' else iso(t)
                prev['rules'][rule] = {'status': 'fail', 'severity': r['severity'], 'first_failed': first}
            elif r['status'] == 'pass':
                if old and old['status'] == 'fail':
                    events.append(dict(base, kind='resolved', first_failed=old['first_failed']))
                prev['rules'][rule] = {'status': 'pass', 'severity': r['severity']}
            else:
                prev['rules'][rule] = {'status': r['status'], 'severity': r['severity']}
        prev['last'] = iso(t)
    # Staleness. Each inventory asset is expected on every surface whose selector it
    # matches. A surface with no window, such as the fleet, is not judged by the clock.
    for a in inventory:
        for s in sch['surfaces']:
            if not matches(a, s['assets']) or s.get('window_hours') is None:
                continue
            seen = [stamp(e['last']) for e in store.values() if e['asset'] == short(a['name']) and e['surface'] == s['id'] and e['last']]
            if not seen or (now - max(seen)).total_seconds() > s['window_hours'] * 3600:
                events.append({'kind': 'stale', 'asset': short(a['name']), 'surface': s['id'], 'owner_team': a.get('owner_team') or s['owner'],
                               'last': iso(max(seen)) if seen else None, 'window_hours': s['window_hours'], 'time': iso(now)})
    stale = {(e['asset'], e['surface']) for e in events if e['kind'] == 'stale'}
    for e in sorted(store.values(), key=lambda e: (e['asset'], e['baseline'])):
        n = [r['status'] for r in e['rules'].values()]
        events.append({'kind': 'status', 'asset': e['asset'], 'baseline': e['baseline'], 'surface': e['surface'], 'last': e['last'],
                       'pass': n.count('pass'), 'fail': n.count('fail'), 'stale': (e['asset'], e['surface']) in stale, 'time': iso(now)})
    return events


def files(paths, ends):
    """Each path, with a directory expanded to the result files inside it."""
    out = []
    for p in paths:
        out += sorted(os.path.join(p, f) for f in os.listdir(p) if f.endswith(ends)) if os.path.isdir(p) else [p]
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--store', required=True)
    p.add_argument('--inventory', required=True)
    p.add_argument('--now', required=True)
    p.add_argument('--arf', nargs='*', default=[])
    p.add_argument('--cklb', nargs='*', default=[])
    p.add_argument('--policy-states')
    p.add_argument('--kube-bench', nargs='*', default=[])
    p.add_argument('--manual', nargs='*', default=[])
    a = p.parse_args()
    now = stamp(a.now)
    evs = [e for f in files(a.arf, ('.xml', '.xml.gz')) for e in from_arf(f)] + [e for f in files(a.cklb, ('.cklb',)) for e in from_cklb(f)]
    evs += from_policy_states(a.policy_states, a.now) if a.policy_states else []
    evs += [e for s in a.kube_bench for e in from_kube_bench(s, a.now)] + [e for f in a.manual for e in from_manual(f)]
    store = json.load(open(a.store, encoding='utf-8')) if os.path.exists(a.store) else {}
    events = run(sorted(evs, key=lambda e: str(e['time'] or a.now)), store, json.load(open(a.inventory, encoding='utf-8')), now)
    with open(a.out, 'a', encoding='utf-8') as f:
        f.writelines(json.dumps(e, sort_keys=True) + '\n' for e in events)
    json.dump(store, open(a.store, 'w', encoding='utf-8'), indent=1, sort_keys=True)
    counts = {k: sum(e['kind'] == k for e in events) for k in ('status', 'alert', 'resolved', 'stale')}
    print(', '.join(f'{v} {k}' for k, v in counts.items()))


if __name__ == '__main__':
    sys.exit(main())
