"""Turn an incident's adversary addresses and domains into a block for the indicator feed.
RS-3.2.1, under IRP Section 5 and isolation.yaml.

The indicator-block step calls this with the incident key and the observables the
incident lead confirmed. It writes one STIX 2.1 bundle that ioc_feed.py merges like any
threat intelligence hand-off, so the block reaches the firewall list, the DNS response
policy zone, and Defender for Endpoint through the platforms the feed already loads.
Each indicator carries the block tier's confidence and expires after the hold period
isolation.yaml sets, unless the incident lead renews it. The guard refuses the whole
request if any observable is KESTREL's own address or name, or not a single value.

Run: python infra/response/incident_block.py <incident> <observable> [<observable> ...]
An observable is ipv4-addr:<address>, domain-name:<name>, or url:<url>. It prints the
bundle and exits 0, or prints the refusal and exits 4.
"""
import datetime, ipaddress, json, os, re, sys, uuid
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'detection'))
import ioc_feed

INCIDENT = re.compile(r'^INC-[0-9]{4}-[0-9]{4}$')
KINDS = {'ipv4-addr', 'domain-name', 'url'}


def parse(obs):
    kind, _, value = str(obs).partition(':')
    if kind not in KINDS or not value or "'" in value:
        return None
    if kind == 'ipv4-addr':
        try:
            ipaddress.IPv4Address(value)
        except ValueError:
            return None
    return kind, value.lower() if kind == 'domain-name' else value


def build(incident, observables, iso, feed_reg, public, now):
    """The bundle, or a refusal that names every observable refused and why."""
    if not INCIDENT.match(str(incident or '')):
        return {'refuse': f'{incident!r} is not an incident key'}
    pol = iso['indicator_block']
    if not observables or len(observables) > pol['max_per_request']:
        return {'refuse': f"A request blocks 1 to {pol['max_per_request']} observables"}
    refused, objects = [], []
    until = (now + datetime.timedelta(days=pol['hold_days'])).strftime('%Y-%m-%dT%H:%M:%SZ')
    stamp = now.strftime('%Y-%m-%dT%H:%M:%SZ')
    for o in observables:
        p = parse(o)
        if not p:
            refused.append(f'{o}: not a single ipv4-addr, domain-name, or url value')
            continue
        kind, value = p
        if ioc_feed.protected({'type': kind, 'value': value}, feed_reg, public):
            refused.append(f'{o}: KESTREL\'s own address or name, which the feed never blocks')
            continue
        objects.append({'type': 'indicator', 'spec_version': '2.1',
                        'id': f'indicator--{uuid.uuid5(uuid.NAMESPACE_URL, incident + kind + value)}',
                        'created': stamp, 'modified': stamp, 'pattern_type': 'stix',
                        'pattern': f"[{kind}:value = '{value}']", 'valid_from': stamp, 'valid_until': until,
                        'confidence': pol['confidence'], 'x_kestrel_source': f'incident:{incident}'})
    if refused:
        return {'refuse': '; '.join(refused)}
    return {'type': 'bundle', 'id': f'bundle--{uuid.uuid5(uuid.NAMESPACE_URL, incident + stamp)}', 'objects': objects}


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    iso = yaml.safe_load(open(os.path.join(HERE, 'isolation.yaml'), encoding='utf-8'))
    out = build(sys.argv[1], sys.argv[2:], iso, ioc_feed.load_register(), ioc_feed.public_addresses(),
                datetime.datetime.now(datetime.timezone.utc))
    print(json.dumps(out, indent=1))
    sys.exit(4 if 'refuse' in out else 0)
