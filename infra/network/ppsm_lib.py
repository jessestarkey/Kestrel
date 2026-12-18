"""What a firewall rule carries across a KESTREL boundary, shared by check_ppsm.py and
ppsm_validate.py so the rule base as written and the rule base as deployed are read the
same way. NE-2.12.
"""

# The ports each App-ID uses by default on the Panorama rule base. DNS falls back to TCP
# for responses too large for UDP, which DNSSEC signatures make common.
APP = {'ssl': {('tcp', 443)}, 'web-browsing': {('tcp', 80)}, 'ocsp': {('tcp', 80)}, 'ntp': {('udp', 123)},
       'ike': {('udp', 500)}, 'ipsec-esp': {('ip', 50)}, 'dns': {('udp', 53), ('tcp', 53)}}


def crossings(rule, cloud):
    """The (boundary, direction) pairs an allow rule crosses, if it reaches outside.

    cloud is the set of cloud spoke zones, whose egress leaves through the access point.
    """
    if rule['action'] != 'allow':
        return set()
    out = set()
    if 'outside' in rule['to']:
        if set(rule['from']) & cloud:
            out.add(('bcap', 'outbound'))
        if set(rule['from']) - cloud - {'outside'}:
            out.add(('disn-dc', 'outbound'))
    if 'outside' in rule['from']:
        out.add(('bcap', 'inbound'))
        if 'dmz' in rule['to']:
            out.add(('iap', 'inbound'))
    return out


def ports(rule, services, unknown=None):
    """The (protocol, port) pairs a rule allows: its named services, or its applications'
    defaults. An application with no known port is passed to unknown, if given."""
    named = [s for s in rule.get('services') or [] if s != 'application-default']
    if named:
        return {(services[s]['protocol'], int(services[s]['port'])) for s in named if s in services}
    out = set()
    for a in rule['applications']:
        if a not in APP:
            if unknown:
                unknown(a)
        else:
            out |= APP[a]
    return out
