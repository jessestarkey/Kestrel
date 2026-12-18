"""Compare the live estate with its baselines and rate each departure. DI-4.3.1 to DI-4.6.1.

The configuration drift job runs this each hour on the key import host, from Ansible
Automation Platform (infra/ansible/verify-configuration-drift.yml). The playbook first
writes each reader's export: the three Resource Graph queries in queries/, the ACAS port
enumeration, and each on-premises host's accepted and latest STIG checklists. This script
then applies monitoring.yaml to them, as follows:

  policy states        a non-compliant KESTREL definition is a departure in the class and
                       area its platform baseline assigns it to
  Defender assessments an unhealthy recommendation on a watched resource type
  resource properties  a setting no policy reads, such as ContentLogging on an AI account
  STIG checklists      a rule the ISSOs accepted as not a finding that the latest scan
                       finds open
  listening services   a port a host answers that no asset type it may be offers

Each finding takes its owner, spoke, and environment from the inventory export, then a
severity from the register's rules. It appends one JSON line per finding and per watched
asset to OUT, which the host's universal forwarder sends to Splunk, and keeps a state file
so a finding's first-seen time survives between runs. With --tickets it writes the service
desk requests to open and the resolved ones to note, which --jira-url then sends.

Usage: python infra/drift/drift.py OUT [--policy-states F] [--assessments F] [--properties F]
       [--services F] [--checklists DIR] --inventory F [--state F] [--tickets F] [--now ISO]
"""
import argparse, datetime as dt, glob, hashlib, ipaddress, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ASSESSMENT = '/providers/microsoft.security/assessments/'
PORT_PLUGINS = {11219, 14272, 34220}
DEVTEST = ('devtest',)


def load(*parts):
    return yaml.safe_load(open(os.path.join(INFRA, *parts), encoding='utf-8'))


def register(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'monitoring.yaml'), encoding='utf-8'))


def baselines():
    """(by policy name: (class, area), by lower-case resource type: class) from the platform baselines."""
    by_policy, by_type = {}, {}
    for b in load('policy', 'azure', 'platform-baselines.yaml')['baselines']:
        by_type[b['type'].lower()] = b['class']
        for area in ('network', 'authentication', 'encryption', 'logging', 'least_functionality'):
            for p in (b.get(area) or {}).get('policies', []):
                by_policy[p] = (b['class'], area)
    return by_policy, by_type


def monitor_of(reg):
    """Each class's monitor, and each monitor's watched areas."""
    out, areas = {}, {}
    for name, m in reg['monitors'].items():
        for c in m.get('classes', []):
            out[c['id'] if isinstance(c, dict) else c] = name
        areas[name] = set(m.get('areas', ['network', 'authentication', 'encryption', 'logging']))
    return out, areas


def places():
    """Every part of the network with its range, from the splunk register's own reader."""
    sys.path.insert(0, os.path.join(INFRA, 'splunk'))
    from render import network_places
    return [(ipaddress.ip_network(p['cidr']), p['segment']) for p in network_places()]


def segment_of(ip, nets):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return ''
    hits = [(n.prefixlen, s) for n, s in nets if a in n]
    return max(hits)[1] if hits else ''


class Context:
    """What the inventory says about each asset: its owner, spoke, environment, and exposure."""

    def __init__(self, inventory, reg, nets):
        self.by_id, self.by_name, self.by_ip = {}, {}, {}
        for r in inventory:
            # The inventory export names tags as the schema does, owner-team for example.
            row = {k.replace('-', '_'): v for k, v in r.items()}
            if row.get('status') == 'retired':
                continue
            if row.get('id'):
                self.by_id[row['id'].lower()] = row
            if row.get('name'):
                self.by_name[row['name'].split('.')[0].lower()] = row
            if row.get('ip'):
                self.by_ip[row['ip']] = row
        seg = load('network', 'segments.yaml')
        self.high = {s for k in reg['high_risk_classes'] for s in seg['high_risk_classes'].get(k, [])}
        self.nets = nets

    def of(self, asset='', ip=''):
        row = self.by_id.get(asset.lower()) or self.by_name.get(asset.split('.')[0].lower()) or self.by_ip.get(ip) or {}
        spoke = row.get('subscription') or row.get('segment_id') or segment_of(ip or row.get('ip', ''), self.nets)
        env = row.get('environment') or ('devtest' if spoke.endswith(DEVTEST) else 'prod')
        return {'owner_team': row.get('owner_team') or 'Unowned', 'spoke': spoke, 'environment': env,
                'high_risk': spoke in self.high or row.get('exposure') == 'public',
                'asset_type': row.get('asset_type', ''), 'class': row.get('class', '')}


def rate(f, ctx):
    """A finding's severity, by the first of the register's rules that matches."""
    if f.get('critical'):
        return 'critical'
    if ctx['high_risk']:
        return 'high'
    if f['monitor'] == 'storage' and f.get('area') == 'network' and ctx['environment'] == 'prod':
        return 'high'
    return 'medium' if ctx['environment'] == 'prod' else 'low'


def from_policy_states(rows, by_policy, cls_mon, areas):
    for r in rows:
        name = r['policyDefinitionId'].rstrip('/').rsplit('/', 1)[-1]
        if name not in by_policy:
            continue  # a policy outside the platform baselines, such as the required tags
        cls, area = by_policy[name]
        mon = cls_mon.get(cls)
        if not mon or area not in areas[mon]:
            continue
        yield {'monitor': mon, 'class': cls, 'area': area, 'asset': r['resourceId'], 'rule': name, 'reader': 'policy-states',
               'detail': f"{r['resourceType']} is {r['complianceState']} with {name}",
               'critical': cls == 'ai-services' and area == 'network'}


def from_assessments(rows, by_type, cls_mon):
    for r in rows:
        rid, _, rule = r['id'].lower().partition(ASSESSMENT)
        parts = rid.split('/providers/')[-1].split('/')
        rtype = '/'.join(parts[:2]) if len(parts) >= 2 else ''
        cls = by_type.get(rtype) or ('vdi-session-host' if rtype == 'microsoft.compute/virtualmachines' else '')
        mon = cls_mon.get(cls)
        if not mon:
            continue
        yield {'monitor': mon, 'class': cls, 'area': 'defender', 'asset': rid, 'rule': rule, 'reader': 'defender-assessments',
               'detail': f"{r['displayName']} ({r.get('severity', '')})"}


def from_properties(rows, reg, by_type):
    checks = reg['monitors']['platform'].get('properties', [])
    for r in rows:
        cls = by_type.get(r['type'].lower())
        for c in checks:
            if c['class'] != cls:
                continue
            have = {x.get('name'): str(x.get('value')).lower() for x in (r.get('capabilities') or [])}
            if have.get(c['capability']) != c['expected']:
                yield {'monitor': 'platform', 'class': cls, 'area': 'logging', 'asset': r['id'], 'rule': c['capability'],
                       'reader': 'resource-properties', 'critical': True,
                       'detail': f"{c['capability']} reads {have.get(c['capability'], 'absent')}, not {c['expected']}: {c['why']}"}


def checklist_class(cklb):
    name = ' '.join(s.get('stig_name', '') for s in cklb.get('stigs', [])).lower()
    if 'windows' in name:
        return 'windows-server'
    if 'red hat' in name or 'rhel' in name:
        return 'rhel-server'
    return 'management-controller'


def from_checklists(directory):
    """Rules accepted as not a finding that the latest scan finds open, per <asset>.accepted.cklb and <asset>.latest.cklb."""
    for acc_path in sorted(glob.glob(os.path.join(directory, '*.accepted.cklb'))):
        asset = os.path.basename(acc_path)[:-len('.accepted.cklb')]
        latest_path = os.path.join(directory, f'{asset}.latest.cklb')
        accepted = json.load(open(acc_path, encoding='utf-8'))
        if not os.path.exists(latest_path):
            yield {'monitor': 'compute', 'class': checklist_class(accepted), 'area': 'stig', 'asset': asset, 'rule': 'no-scan',
                   'reader': 'stig-checklists', 'detail': 'No latest scan to compare with the accepted checklist'}
            continue
        latest = json.load(open(latest_path, encoding='utf-8'))
        was = {r['group_id']: r['status'] for s in accepted['stigs'] for r in s['rules']}
        for s in latest['stigs']:
            for r in s['rules']:
                if r['status'] == 'open' and was.get(r['group_id']) == 'not_a_finding':
                    yield {'monitor': 'compute', 'class': checklist_class(accepted), 'area': 'stig', 'asset': asset,
                           'rule': r['group_id'], 'reader': 'stig-checklists',
                           'detail': f"{r.get('rule_version', '')} was accepted as not a finding and is now open ({r.get('severity', '')})"}


def permitted(policy):
    """Each segment's permitted ports, and each asset type's, from the service restriction policy."""
    by_type, by_seg = {}, {}
    for t in policy['asset_types']:
        ports = {p for s in t['services'] for p in s['ports']}
        by_type[t['id']] = ports
        for seg in t['placed_in']:
            by_seg.setdefault(seg, set()).update(ports)
    return by_type, by_seg


def allows(ports, proto, port):
    for p in ports:
        pr, _, rng = p.partition('/')
        lo, _, hi = rng.partition('-')
        if pr == proto and int(lo) <= port <= int(hi or lo):
            return True
    return False


def from_services(rows, ctx_of, nets):
    by_type, by_seg = permitted(load('network', 'service-restriction.yaml'))
    seen = set()
    for r in rows:
        if int(r.get('pluginID', 0)) not in PORT_PLUGINS or int(r.get('port', 0)) == 0:
            continue
        ip, proto, port = r['ip'], r['protocol'].lower(), int(r['port'])
        if (ip, proto, port) in seen:
            continue
        seen.add((ip, proto, port))
        ctx = ctx_of(r.get('dnsName', ''), ip)
        seg = segment_of(ip, nets)
        ports = by_type.get(ctx['asset_type']) if ctx['asset_type'] in by_type else by_seg.get(seg, set())
        if not allows(ports, proto, port):
            yield {'monitor': 'services', 'class': ctx['asset_type'] or seg, 'area': 'services', 'asset': r.get('dnsName') or ip,
                   'ip': ip, 'rule': f'{proto}/{port}', 'reader': 'listening-services',
                   'detail': f"{proto}/{port} answers on {r.get('dnsName') or ip} in {seg or 'an unplaced range'}, which its asset type does not list"}


def key(f):
    return hashlib.sha256(f"{f['monitor']}|{f['asset']}|{f['rule']}".encode()).hexdigest()[:16]


def run(reg, exports, inventory, state, now, nets=None):
    """(result lines, new state, ticket plan) for one run."""
    nets = nets if nets is not None else places()
    ctx = Context(inventory, reg, nets)
    by_policy, by_type = baselines()
    cls_mon, areas = monitor_of(reg)
    raw = []
    raw += from_policy_states(exports.get('policy-states', []), by_policy, cls_mon, areas)
    raw += from_assessments(exports.get('defender-assessments', []), by_type, cls_mon)
    raw += from_properties(exports.get('resource-properties', []), reg, by_type)
    if exports.get('stig-checklists'):
        raw += from_checklists(exports['stig-checklists'])
    raw += from_services(exports.get('listening-services', []), ctx.of, nets)

    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    lines, current = [], {}
    for f in raw:
        k = key(f)
        if k in current:
            continue
        c = ctx.of(f['asset'], f.get('ip', ''))
        sev = rate(f, c)
        first = state.get(k, {}).get('first_seen', stamp)
        due = dt.datetime.strptime(first, '%Y-%m-%dT%H:%M:%SZ') + dt.timedelta(hours=reg['severities'][sev]['fix_within_hours'])
        rec = {'time': stamp, 'kind': 'finding', 'status': 'open', 'key': k, 'monitor': f['monitor'], 'class': f['class'],
               'area': f['area'], 'asset': f['asset'], 'rule': f['rule'], 'reader': f['reader'], 'detail': f['detail'],
               'owner_team': c['owner_team'], 'spoke': c['spoke'], 'environment': c['environment'], 'severity': sev,
               'queue': reg['severities'][sev]['queue'], 'first_seen': first, 'fix_by': due.strftime('%Y-%m-%dT%H:%M:%SZ')}
        current[k] = rec
        lines.append(rec)
    resolved = [dict(state[k], time=stamp, status='resolved') for k in sorted(set(state) - set(current))]
    lines += resolved

    # One line per watched asset, so the dashboards can count conformance by team and spoke.
    assets = {}
    for r in (x for x in inventory if x.get('status') != 'retired'):
        rtype = (r.get('type') or '').lower()
        cls = r.get('class') or by_type.get(rtype) or ('vdi-session-host' if rtype == 'microsoft.compute/virtualmachines' else '')
        mon = cls_mon.get(cls)
        name = r.get('id') or r.get('name')
        if not mon or not name:
            continue
        c = ctx.of(name, r.get('ip', ''))
        ident = name.lower() if r.get('id') else name.split('.')[0]
        assets[(mon, ident)] = {'time': stamp, 'kind': 'asset', 'monitor': mon, 'class': cls, 'asset': ident,
                                'owner_team': c['owner_team'], 'spoke': c['spoke'], 'environment': c['environment']}
    for rec in assets.values():
        rec['open_findings'] = sum(1 for f in current.values() if f['monitor'] == rec['monitor'] and f['asset'].lower() == rec['asset'].lower())
        lines.append(rec)

    t = reg['tickets']
    plan = {'service_desk': t['service_desk'], 'request_type': t['request_type'],
            'open': [{'key': k, 'team': f['owner_team'], 'summary': f"[{k}] {f['severity']} {f['monitor']} finding on {f['asset']}: {f['rule']}",
                      'description': f"{f['detail']}. Fix by {f['fix_by']}, or record a disposition: " + ', '.join(d['id'] for d in t['dispositions']) + '.'}
                     for k, f in current.items() if k not in state],
            'close': [{'key': r['key'], 'summary_prefix': f"[{r['key']}]"} for r in resolved]}
    return lines, current, plan


def send(plan, url, token, service_desk_id, request_type_id):
    """Open a request for each new finding, and comment on each resolved finding's request.

    The owning team closes a request with its disposition, so a resolved finding is
    noted rather than closed for them. NOTIONAL: the desk and request type IDs are
    confirmed on the live service desk.
    """
    import urllib.parse, urllib.request
    head = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    call = lambda path, body=None, method='GET': json.load(urllib.request.urlopen(urllib.request.Request(
        url + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers=head)))
    for r in plan['open']:
        call('/rest/servicedeskapi/request', {'serviceDeskId': service_desk_id, 'requestTypeId': request_type_id,
                                              'requestFieldValues': {'summary': r['summary'], 'description': r['description']}}, 'POST')
    for r in plan['close']:
        jql = f'project = KSD AND summary ~ "{r["key"]}" AND resolution = Unresolved'
        for issue in call('/rest/api/2/search?' + urllib.parse.urlencode({'jql': jql, 'fields': 'summary'}))['issues']:
            call(f"/rest/api/2/issue/{issue['key']}/comment", {'body': 'The configuration drift job no longer sees this finding. Record the disposition and close the request.'}, 'POST')


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--policy-states')
    ap.add_argument('--assessments')
    ap.add_argument('--properties')
    ap.add_argument('--services')
    ap.add_argument('--checklists')
    ap.add_argument('--inventory', required=True)
    ap.add_argument('--state')
    ap.add_argument('--tickets')
    ap.add_argument('--register')
    ap.add_argument('--now', help='an ISO time, for tests')
    ap.add_argument('--jira-url', help='send the ticket plan to this service desk, with JIRA_TOKEN, SERVICE_DESK_ID, and REQUEST_TYPE_ID from the environment')
    a = ap.parse_args(argv)
    read = lambda p: json.load(open(p, encoding='utf-8')) if p else []
    exports = {'policy-states': read(a.policy_states), 'defender-assessments': read(a.assessments),
               'resource-properties': read(a.properties), 'listening-services': read(a.services),
               'stig-checklists': a.checklists}
    state = read(a.state) if a.state and os.path.exists(a.state) else {}
    now = dt.datetime.fromisoformat(a.now.replace('Z', '+00:00')) if a.now else dt.datetime.now(dt.timezone.utc)
    lines, current, plan = run(register(a.register), exports, read(a.inventory), state, now)
    with open(a.out, 'a', encoding='utf-8') as f:
        for rec in lines:
            f.write(json.dumps(rec) + '\n')
    if a.state:
        json.dump(current, open(a.state, 'w', encoding='utf-8'), indent=1)
    if a.tickets:
        json.dump(plan, open(a.tickets, 'w', encoding='utf-8'), indent=1)
    if a.jira_url:
        send(plan, a.jira_url, os.environ['JIRA_TOKEN'], os.environ['SERVICE_DESK_ID'], os.environ['REQUEST_TYPE_ID'])
    findings = [r for r in lines if r['kind'] == 'finding' and r['status'] == 'open']
    print(f"{len(findings)} open findings, {len(plan['close'])} resolved, across {sum(1 for r in lines if r['kind'] == 'asset')} watched assets")
    return 0


if __name__ == '__main__':
    sys.exit(main())
