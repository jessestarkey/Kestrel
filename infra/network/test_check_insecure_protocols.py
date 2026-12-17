"""Prove check_insecure_protocols.py rejects a register that breaks one of its rules.

Each case edits a copy of insecure-protocols.yaml and runs the check on the copy. The
exception cases add one exception, whose review date sits a year past the demo clock, so
only the field each case breaks makes it fail.
Run from the repository root: python infra/network/test_check_insecure_protocols.py
"""
import datetime as dt, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_insecure_protocols.py')
CLOCK = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
ORIG = open(os.path.join(HERE, 'insecure-protocols.yaml'), encoding='utf-8').read()
LATER = CLOCK + dt.timedelta(days=365)
EXCEPTION = ('exceptions:\n  - id: IPX-001\n    protocol: ftp\n    segment: dc-app-hosts\n    peers: [dc-app-01]\n'
             '    no_tunnel_reason: The vendor client cannot carry a tunnel\n    monitoring: Every session raises a finding\n'
             f'    ppsm: [PPS-07]\n    decision: CCB-2028-001\n    review_by: {LATER}\n    rules: []\n')
EARLIER = CLOCK - dt.timedelta(days=1)
CASES = {
    'a protocol with no replacement': ('    replacement: SSH through CyberArk\'s session hosts\n    found_by: [hub-traffic, acas]\n  - id: ftp',
                                       '    replacement: ""\n    found_by: [hub-traffic, acas]\n  - id: ftp'),
    'a protocol found by an undefined method': ('    found_by: [acas, host-baseline]\n', '    found_by: [acas, guesswork]\n'),
    'a protocol with no App-ID left to the traffic logs': ('    found_by: [acas, decryption-logs]\n', '    found_by: [hub-traffic]\n'),
    'a rule base application left unreviewed': ('  encrypted: [ssl, ssh]\n', '  encrypted: [ssl]\n'),
    'an application reviewed twice': ('  encrypted: [ssl, ssh]\n', '  encrypted: [ssl, ssh, ntp]\n'),
    'cleartext DNS on a rule its entry omits': ('      rules: [f25-devtest-to-shared-services, f41-vdi-image-build, f51-session-hosts-to-shared-services, f29-dns-forwarding]\n',
                                                '      rules: [f25-devtest-to-shared-services, f51-session-hosts-to-shared-services, f29-dns-forwarding]\n'),
    'revocation HTTP no longer permitted': ('    - application: web-browsing\n      rules: [f29-revocation]\n',
                                            '    - application: web-browsing\n      rules: []\n'),
    'a cleartext entry citing an unknown PPS entry': ('      ppsm: [PPS-07]\n', '      ppsm: [PPS-99]\n'),
    'a cleartext entry with no reason': ('      reason: ICMP echo carries no data, and only the vulnerability scanners may send it.\n', '      reason: ""\n'),
    'a detection that misses an App-ID': ('    app_ids: [rsh, rlogin]\n', '    app_ids: [rsh, rlogin, rexec]\n'),
    'a finding with no status': ('    status: disabled\n', '    status: fixed\n'),
    'an open finding past its due date': ('    status: disabled\n', f'    status: open\n    due: {EARLIER}\n'),
    'an exception outside the segment plan': ('exceptions: []\n', EXCEPTION.replace('dc-app-hosts', 'nowhere')),
    'an exception with no peers': ('exceptions: []\n', EXCEPTION.replace('[dc-app-01]', '[]')),
    'an exception with no tunnel or reason': ('exceptions: []\n', EXCEPTION.replace('    no_tunnel_reason: The vendor client cannot carry a tunnel\n', '')),
    'an exception with no raised monitoring': ('exceptions: []\n', EXCEPTION.replace('Every session raises a finding', '')),
    'an exception with no PPS entry': ('exceptions: []\n', EXCEPTION.replace('[PPS-07]', '[]')),
    'an exception with no board decision': ('exceptions: []\n', EXCEPTION.replace('CCB-2028-001', 'pending')),
    'an exception past its review date': ('exceptions: []\n', EXCEPTION.replace(str(LATER), str(EARLIER))),
    'an exception for a protocol not prohibited': ('exceptions: []\n', EXCEPTION.replace('protocol: ftp', 'protocol: gopher')),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'insecure-protocols.yaml')
    for name, text in (('the unbroken register', ORIG), ('a valid exception', ORIG.replace('exceptions: []\n', EXCEPTION))):
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'{name} fails the check:\n{r.stdout}')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches insecure-protocols.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
