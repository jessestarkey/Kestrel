"""Decide which just-in-time port windows to open and which to close. NE-2.7.2.

jit-port-access.yml runs this with the approved JIT Port Access requests from the
service desk and the NSG rules a window has already opened, as JSON on stdin. It prints
the rules to create and the rule names to delete. A request opens a window only when all
of these hold: (1) its record ID has the service desk's form, (2) it links an approved
change or an open incident, (3) its window lasts no longer than the register's maximum,
(4) its source address sits inside a source subnet the target allows, and (5) the window
is open now. Every rule past its end is closed, whatever the request says now.

The register is infra/network/remote-access.yaml, under CMP Section 10.

Input:  {"now": ISO time, "requests": [{key, links: [...], target, source, start, end}],
         "rules": [{name, priority, description}]}, or the playbook's raw form: the
         service desk's "issues" with the form's "fields" map, and the NSG's "nsg_rules".
Output: {"open": [{name, priority, source, destination, port, protocol, description}],
         "close": [name, ...], "refused": [{key, reason}]}
"""
import datetime, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REG = yaml.safe_load(open(os.path.join(HERE, 'remote-access.yaml'), encoding='utf-8'))['jit']


def spoke_subnets(spoke):
    t = open(os.path.join(ROOT, 'infra', 'landing-zone', 'spokes', f'{spoke}.tfvars'), encoding='utf-8').read()
    block = re.search(r'^subnets = \{(.*?)^\}', t, re.M | re.S).group(1)
    return dict(re.findall(r'^\s*"?([\w-]+)"?\s*=\s*"([\d./]+)"', block, re.M))


def when(text):
    return datetime.datetime.fromisoformat(text.replace('Z', '+00:00')).replace(tzinfo=None)


def normalize(data):
    """Turn the service desk's issues and the NSG's rules into the decision's input."""
    if 'issues' not in data:
        return data
    f = data['fields']
    requests = [{'key': i['key'],
                 'links': [{'type': l['type']['name'].lower(), 'id': (l.get('outwardIssue') or l.get('inwardIssue') or {}).get('key')}
                           for l in i['fields'].get('issuelinks', [])],
                 'target': {'spoke': 'vdi', 'subnet': i['fields'][f['subnet']]},
                 'source': i['fields'][f['source']], 'start': i['fields'][f['start']], 'end': i['fields'][f['end']]}
                for i in data['issues']]
    rules = [{'name': r['name'], 'priority': r['properties']['priority'], 'description': r['properties'].get('description', '')}
             for r in data.get('nsg_rules', [])]
    return {'now': data['now'], 'requests': requests, 'rules': rules}


def decide(data):
    data = normalize(data)
    now = when(data['now'])
    longest = datetime.timedelta(hours=REG['max_hours'])
    lo, hi = REG['priority_range']
    open_rules, close, refused = [], [], []

    # Close every window past its end. The rule's description carries its end time.
    live = {}
    for r in data.get('rules', []):
        if not r['name'].startswith(REG['rule_prefix']):
            continue
        m = re.search(r'until (\S+)', r.get('description', ''))
        if not m or when(m.group(1)) <= now:
            close.append(r['name'])
        else:
            live[r['name']] = r['priority']

    used = set(live.values())
    for q in data.get('requests', []):
        key, name = q['key'], REG['rule_prefix'] + q['key'].lower()
        if not re.fullmatch(REG['record_id'], key):
            refused.append({'key': key, 'reason': 'not a JIT Port Access record'})
            continue
        if not any(l.get('type') in REG['requires_one_of'] for l in q.get('links', [])):
            refused.append({'key': key, 'reason': 'links no approved change or open incident'})
            continue
        start, end = when(q['start']), when(q['end'])
        if end - start > longest or end <= start:
            refused.append({'key': key, 'reason': f"window is not between zero and {REG['max_hours']} hours"})
            continue
        target = next((t for t in REG['targets'] if t['spoke'] == q['target']['spoke'] and q['target']['subnet'] in t['subnets']), None)
        if target is None:
            refused.append({'key': key, 'reason': 'target is not a JIT target'})
            continue
        subnets = spoke_subnets(target['spoke'])
        src = ipaddress.ip_network(q['source'])
        if src.num_addresses != 1 or not any(src.subnet_of(ipaddress.ip_network(subnets[s])) for s in target['sources']):
            refused.append({'key': key, 'reason': 'source is not one address in an allowed source subnet'})
            continue
        if not start <= now < end or name in live:
            continue
        free = next((p for p in range(lo, hi + 1) if p not in used), None)
        if free is None:
            refused.append({'key': key, 'reason': 'no free JIT priority'})
            continue
        used.add(free)
        open_rules.append({'name': name, 'priority': free, 'source': str(src),
                           'destination': subnets[q['target']['subnet']], 'port': target['port'],
                           'protocol': target['protocol'], 'description': f"{key} until {q['end']}"})
    return {'open': open_rules, 'close': sorted(close), 'refused': refused}


if __name__ == '__main__':
    src = sys.stdin if len(sys.argv) < 2 or sys.argv[1] == '-' else open(sys.argv[1], encoding='utf-8')
    print(json.dumps(decide(json.load(src))))
