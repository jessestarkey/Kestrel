"""Resolve each private endpoint's name from inside KESTREL. NE-2.1.3.

The daily endpoint posture job runs this on the key import host. For each endpoint in
private-endpoints.yaml it resolves the service's name through KESTREL's own resolvers,
which must answer only with addresses in the service's spoke's private endpoint subnet.
A public address, an address in another subnet, or no answer means the service would be
reached some other way, or not at all. It appends one JSON line per endpoint to OUT, which
the host's forwarder sends to Splunk, and exits non-zero if any endpoint fails.

Usage: python infra/network/endpoint_posture.py OUT [private-endpoints.yaml]
"""
import ipaddress, json, os, re, socket, sys
from datetime import datetime, timezone
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SPOKES = os.path.join(HERE, '..', 'landing-zone', 'spokes')
SERVICES = os.path.join(HERE, 'service-integration.yaml')


def subnet(spoke, spokes_dir=SPOKES):
    """The spoke's private endpoint subnet, from its tfvars. The recovery keys
    subscription has its own root, which names the subnet private_endpoint_prefix."""
    path = os.path.join(spokes_dir, f'{spoke}.tfvars')
    if os.path.exists(path):
        pattern = r'^\s*private-endpoints\s*=\s*"([^"]+)"'
    else:
        path = os.path.join(spokes_dir, '..', spoke, 'kestrel.auto.tfvars')
        pattern = r'^\s*private_endpoint_prefix\s*=\s*"([^"]+)"'
    text = open(path, encoding='utf-8').read()
    return ipaddress.ip_network(re.search(pattern, text, re.M).group(1))


def problems(expected, answers):
    """What is wrong with one endpoint, given its subnet and the addresses its name resolved to."""
    if not answers:
        return ['its name did not resolve']
    out = []
    for a in answers:
        ip = ipaddress.ip_address(a)
        if not ip.is_private:
            out.append(f'its name resolved to the public address {a}')
        elif ip not in expected:
            out.append(f'its name resolved to {a}, outside its private endpoint subnet {expected}')
    return out


def main():
    reg = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'private-endpoints.yaml'), encoding='utf-8'))
    spoke_of = {s['id']: s['spoke'] for s in yaml.safe_load(open(SERVICES, encoding='utf-8'))['services']}
    now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    failed = 0
    with open(sys.argv[1], 'a', encoding='utf-8') as out:
        for e in reg['endpoints']:
            if e.get('delegated_to'):
                continue
            expected = subnet(spoke_of[e['service']])
            try:
                answers = sorted({i[4][0] for i in socket.getaddrinfo(e['fqdn'], None, socket.AF_INET)})
            except OSError:
                answers = []
            found = problems(expected, answers)
            failed += bool(found)
            out.write(json.dumps({'time': now, 'service': e['service'], 'fqdn': e['fqdn'], 'expected': str(expected),
                                  'resolved': answers, 'status': 'failed' if found else 'ok', 'problems': found}) + '\n')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
