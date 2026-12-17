"""Prove check_dns.py rejects a register that breaks one of its rules.

Each case edits a copy of dns.yaml and runs the check on the copy.
Run from the repository root: python infra/network/test_check_dns.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_dns.py')
ORIG = open(os.path.join(HERE, 'dns.yaml'), encoding='utf-8').read()
CASES = {
    'a site with one resolver': ('        - { name: gs-spares-nios-02.kestrel.mil, address: 10.50.0.54 }\n', ''),
    'a site resolver that also serves the IT ranges': ('gs-spares-nios-01.kestrel.mil', 'dc-nios-01.kestrel.mil'),
    'site clients inside the IT ranges': ('      clients: [10.50.0.0/24]', '      clients: [10.10.200.0/24]'),
    'a site holding the public zone': ('      zone: spares.ot.kestrel.mil', '      zone: kestrel.mil'),
    'a site holding a forwarded zone': ('  dmz_zone: itot.kestrel.mil', '  dmz_zone: disa.mil'),
    'a site built in no phase': ('      phase: 2\n', '      phase: 1\n'),
    'the alternate site with no resolver': ('    - { name: alt-nios-01.kestrel.mil, location: alternate site, role: recursive }\n', ''),
    'both cloud resolvers in one zone': ('availability_zone: "2"', 'availability_zone: "1"'),
    'the hidden primary answering clients': ('location: data center, role: hidden-primary', 'location: data center, role: recursive'),
    'recursion for an outside range': ('  allow_from: [10.10.0.0/16, 10.20.0.0/16, 10.30.0.0/16]\n', '  allow_from: [10.10.0.0/16, 10.20.0.0/16, 10.30.0.0/16, 0.0.0.0/0]\n'),
    'validation off': ('validation:\n  enabled: true\n', 'validation:\n  enabled: false\n'),
    'a zone exempt from validation': ('  negative_trust_anchors: []\n', '  negative_trust_anchors: [disa.mil]\n'),
    'forwarding to the wrong list': ('  forward_to: dod-resolvers\n', '  forward_to: cssp-endpoints\n'),
    'a private forward address': ('198.51.100.53, ', '10.10.4.5, '),
    'a named destination left unresolvable': ('    - { zone: cisa.gov, rules: [f30-dependency-track-to-advisory-feeds] }\n', ''),
    'a zone forwarded idly': ('    - { zone: cisa.gov, rules', '    - { zone: example.com, rules: [f29-time] }\n    - { zone: cisa.gov, rules'),
    'a zone citing a rule that is gone': ('    - { zone: usno.navy.mil, rules: [f29-time] }\n', '    - { zone: usno.navy.mil, rules: [f29-time, f29-sundial] }\n'),
    'an address list unaccounted for': ('cds-endpoints, ', ''),
    'an RSA key signing key': ('    ksk: { algorithm: ECDSAP384SHA384', '    ksk: { algorithm: RSASHA256'),
    'plain NSEC': ('    next_secure: NSEC3\n', '    next_secure: NSEC\n'),
    'a zone signing key kept too long': ('rollover_days: 30,', 'rollover_days: 365,'),
    'no automatic key rollover': ('auto_rollover: true', 'auto_rollover: false'),
    'a public record at a private address': ('    - { name: portal.kestrel.mil, address: 203.0.113.10 }\n', '    - { name: portal.kestrel.mil, address: 10.20.16.10 }\n'),
    'a public record off the access point': ('    - { name: portal.kestrel.mil, address: 203.0.113.10 }\n', '    - { name: portal.kestrel.mil, address: 203.0.113.99 }\n'),
    'an internal host in the public zone': ('    - { name: portal.kestrel.mil, address: 203.0.113.10 }\n', '    - { name: dc-nios-01.kestrel.mil, address: 203.0.113.10 }\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'dns.yaml')
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        sys.exit('the unbroken register fails the check')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches dns.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
