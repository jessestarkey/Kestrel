"""Merge vetted indicators into KESTREL's feed, age them, and write each platform's load.
DE-1.3.5, under ioc-feed.yaml and CMP Section 11.

The Splunk SOAR indicator playbook runs this after each hand-off from threat intelligence
(tools/risk/indicators.py handoff()). It does four things:
  merge     each indicator's single observable joins the feed under one key per
            observable, keeping the higher confidence, the later valid_until, and every
            source that sent it. An indicator whose pattern compares more than one value
            cannot be loaded anywhere as a list entry, so it is returned for the analyst.
  age       an entry whose valid_until has passed is retired, and leaves every platform
  tier      each entry takes the highest tier its confidence reaches, and an entry on
            KESTREL's own addresses or names never reaches a blocking platform
  render    the Enterprise Security collections, the firewall list, the DNS zone's
            entries, and the Defender for Endpoint import body, within each limit

  python ioc_feed.py FEED.json BUNDLE.json OUT_DIR   updates FEED.json and writes OUT_DIR
"""
import datetime, ipaddress, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
HASHES = {'SHA-256': 'FileSha256', 'SHA-1': 'FileSha1', 'MD5': 'FileMd5'}
SIMPLE = re.compile(r"^\[\s*(ipv4-addr|domain-name|url):value\s*=\s*'([^']+)'\s*\]$|"
                    r"^\[\s*file:hashes\.'?(SHA-256|SHA-1|MD5)'?\s*=\s*'([0-9A-Fa-f]+)'\s*\]$")


def load_register(path=None):
    return yaml.safe_load(open(path or os.path.join(HERE, 'ioc-feed.yaml'), encoding='utf-8'))


def observable(pattern):
    """(type, value, hash algorithm) for a pattern that compares one value, or None."""
    m = SIMPLE.match((pattern or '').strip())
    if not m:
        return None
    if m.group(1):
        return m.group(1), m.group(2).lower() if m.group(1) == 'domain-name' else m.group(2), None
    return 'file', m.group(4).lower(), m.group(3)


def day(ts):
    return datetime.date.fromisoformat(ts[:10])


def merge(feed, bundle, today):
    """Add the bundle's indicators to the feed. Returns the IDs held back for the analyst."""
    held = []
    for ind in (o for o in bundle.get('objects') or [] if o.get('type') == 'indicator'):
        obs = observable(ind.get('pattern'))
        if not obs:
            held.append(ind.get('id'))
            continue
        kind, value, algo = obs
        key = f'{kind}:{value}'
        new = {'type': kind, 'value': value, 'algorithm': algo, 'confidence': ind['confidence'],
               'valid_until': ind['valid_until'], 'sources': [ind['x_kestrel_source']],
               'stix_ids': [ind['id']], 'first_seen': today.isoformat()}
        old = feed.get(key)
        if old:
            new['confidence'] = max(old['confidence'], new['confidence'])
            new['valid_until'] = max(old['valid_until'], new['valid_until'])
            new['sources'] = sorted(set(old['sources']) | set(new['sources']))
            new['stix_ids'] = sorted(set(old['stix_ids']) | set(new['stix_ids']))
            new['first_seen'] = old['first_seen']
        feed[key] = new
    return held


def age(feed, today):
    """Retire every entry whose valid_until has passed. Returns the retired keys."""
    gone = sorted(k for k, e in feed.items() if day(e['valid_until']) <= today)
    for k in gone:
        del feed[k]
    return gone


def tier_of(entry, reg):
    for name, t in sorted(reg['tiers'].items(), key=lambda kv: -kv[1]['min_confidence']):
        if entry['confidence'] >= t['min_confidence']:
            return name
    return None


def protected(entry, reg, public):
    """Whether an entry names KESTREL's own address or name, which no platform may block."""
    nb = reg['never_block']
    v = entry['value']
    if entry['type'] == 'ipv4-addr':
        try:
            ip = ipaddress.ip_address(v)
        except ValueError:
            return True
        return any(ip in ipaddress.ip_network(n) for n in nb['networks']) or v in public
    host = v if entry['type'] == 'domain-name' else re.sub(r'^[a-z]+://', '', v).split('/')[0].split(':')[0]
    return any(host == d or host.endswith('.' + d) for d in nb['domains'])


def render(feed, reg, public, register_count):
    """Each platform's load, and the entries kept from a blocking platform with why."""
    out = {'siem': {c: [] for c in reg['platforms']['siem']['collections'].values()},
           'firewall': [], 'dns': [], 'endpoint': [], 'kept_from_blocking': []}
    plat = reg['platforms']
    ep_room = 15000 - plat['endpoint']['reserve_for_register'] - register_count
    # Highest confidence first, so a limit drops the weakest entries.
    entries = sorted(feed.values(), key=lambda e: (-e['confidence'], e['type'], e['value']))[:reg['aging']['max_entries']]
    for e in entries:
        name = tier_of(e, reg)
        tier = reg['tiers'][name] if name else {'firewall': 'none', 'dns': 'none', 'endpoint': 'none'}
        desc = f"{', '.join(e['stix_ids'])}. Source: {', '.join(e['sources'])}. Expires {e['valid_until'][:10]}."
        coll = plat['siem']['collections'][e['type']]
        field = {'ip_intel': 'ip', 'domains': 'domain', 'http_intel': 'url', 'file_intel': 'file_hash'}[coll]
        out['siem'][coll].append({field: e['value'], 'description': desc, 'weight': e['confidence']})
        own = protected(e, reg, public)
        if own and (tier['firewall'] == 'block' or tier['dns'] == 'block' or 'Block' in tier['endpoint']):
            out['kept_from_blocking'].append(f"{e['type']}:{e['value']}")
        if e['type'] in plat['firewall']['takes'] and tier['firewall'] == 'block' and not own:
            out['firewall'].append(e['value'])
        if e['type'] in plat['dns']['takes'] and tier['dns'] == 'block' and not own:
            out['dns'].append(f"{e['value']}.{plat['dns']['zone']}")
        if e['type'] in plat['endpoint']['takes'] and tier['endpoint'] != 'none' and len(out['endpoint']) < ep_room:
            itype = {'ipv4-addr': 'IpAddress', 'domain-name': 'DomainName', 'url': 'Url'}.get(e['type']) or HASHES[e['algorithm']]
            action = 'Audit' if own else tier['endpoint']
            out['endpoint'].append({'indicatorValue': e['value'], 'indicatorType': itype, 'action': action,
                                    'title': f"Feed: {e['type']} {e['value']}", 'description': desc,
                                    'expirationTime': e['valid_until'], 'severity': 'High' if action != 'Audit' else 'Medium',
                                    'generateAlert': True})
    return out


def public_addresses():
    dns = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'network', 'dns.yaml'), encoding='utf-8'))
    return set(dns['public_zone']['access_point_addresses'])


def register_count():
    reg = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'endpoint', 'indicators.yaml'), encoding='utf-8'))
    return len(reg.get('file') or []) + len(reg.get('network') or [])


if __name__ == '__main__':
    reg = load_register()
    today = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    feed = json.load(open(sys.argv[1], encoding='utf-8')) if os.path.exists(sys.argv[1]) else {}
    held = merge(feed, json.load(open(sys.argv[2], encoding='utf-8')), today)
    gone = age(feed, today)
    out = render(feed, reg, public_addresses(), register_count())
    os.makedirs(sys.argv[3], exist_ok=True)
    json.dump(feed, open(sys.argv[1], 'w', encoding='utf-8'), indent=1, sort_keys=True)
    json.dump(out, open(os.path.join(sys.argv[3], 'loads.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(sys.argv[3], 'kestrel-indicators.txt'), 'w', encoding='utf-8').write(''.join(v + '\n' for v in out['firewall']))
    print(json.dumps({'entries': len(feed), 'held_for_analyst': held, 'retired': gone,
                      'kept_from_blocking': out['kept_from_blocking']}, indent=1))
