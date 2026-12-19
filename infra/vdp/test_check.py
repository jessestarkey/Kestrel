"""Prove check.py rejects a disclosure program that breaks its rules. AP-5.10.1 to
AP-5.10.3.

Each case copies the program and security.txt into a temporary folder outside the
repository, edits one, and runs the check on the copies. No report has arrived yet, so
the report cases first add a valid one and then break it. Expiry cases are built from
the demo clock, so they do not go stale when the clock moves.
Run from the repository root: python infra/vdp/test_check.py
"""
import datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check.py')
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
EXPIRES = 'Expires: 2029-08-31T00:00:00Z'
REPORT = ('reports: []\n', 'reports:\n  - id: VDR-001\n    dc3_ref: DC3-VDP-0001\n    host: portal.kestrel.mil\n    relayed: 2029-03-05\n    validated: 2029-03-07\n'
          '    disposition: confirmed\n    written_disposition: Reproduced on the sign-in page and fixed under the VPMP\n    tier: 14-day\n    ticket: VULN-101\n'
          '    disclosure_date: 2029-04-30\n    credit: credited\n')


def with_report(old, new):
    return ('program.yaml', [REPORT, (old, new)])


CASES = {
    'a public host left out of scope': ('program.yaml', [(', assistant.kestrel.mil]', ']')]),
    'denial of service allowed': ('program.yaml', [('[Denial of service, Social engineering', '[Social engineering')]),
    'a security.txt with no contact': ('security.txt', [('Contact: https://www.dc3.mil/', 'Contacts: https://www.dc3.mil/')]),
    'a security.txt with two expiry dates': ('security.txt', [(EXPIRES, EXPIRES + '\nExpires: 2029-01-31T00:00:00Z')]),
    'a security.txt that has expired': ('security.txt', [(EXPIRES, f'Expires: {clock.isoformat()}T00:00:00Z')]),
    'a security.txt more than a year ahead': ('security.txt', [(EXPIRES, f'Expires: {(clock + datetime.timedelta(days=400)).isoformat()}T00:00:00Z')]),
    'a security.txt missing a host': ('security.txt', [('Canonical: https://assistant.kestrel.mil/.well-known/security.txt\n', '')]),
    'a different policy': ('security.txt', [('Policy: https://www.dc3.mil/', 'Policy: https://kestrel.mil/')]),
    'an unserved file with no owner': ('program.yaml', [('  owner: Platform Team\n  due: 2029-03-31\n', '  due: 2029-03-31\n')]),
    'an unmonitored queue': ('program.yaml', [('  monitored_by: The on-call security analyst, every business day\n', '')]),
    'reports rated off the VPMP': ('program.yaml', [('  severity_scale: VPMP\n', '  severity_scale: CVSS\n')]),
    'a report validated late': with_report('    validated: 2029-03-07\n', '    validated: 2029-03-12\n'),
    'a report with no written disposition': with_report('    written_disposition: Reproduced on the sign-in page and fixed under the VPMP\n', ''),
    'a confirmed report with no tier': with_report('    tier: 14-day\n', '    tier: high\n'),
    'a confirmed report with no disclosure date': with_report('    disclosure_date: 2029-04-30\n', ''),
    'a confirmed report with no credit decision': with_report('    credit: credited\n', ''),
}

failed = []
tmp = tempfile.mkdtemp()
try:
    def reset():
        for n in ('program.yaml', 'security.txt'):
            shutil.copyfile(os.path.join(HERE, n), os.path.join(tmp, n))

    def run():
        return subprocess.run([sys.executable, CHECK, os.path.join(tmp, 'program.yaml'), os.path.join(tmp, 'security.txt')], capture_output=True, text=True)

    reset()
    if run().returncode:
        sys.exit('the unbroken files fail the check: ' + run().stdout)
    reset()
    p = os.path.join(tmp, 'program.yaml')
    text = open(p, encoding='utf-8').read().replace(*REPORT)
    open(p, 'w', encoding='utf-8').write(text)
    if run().returncode:
        sys.exit('a valid report fails the check: ' + run().stdout)
    for name, (rel, edits) in CASES.items():
        reset()
        path = os.path.join(tmp, rel)
        text = open(path, encoding='utf-8').read()
        for old, new in edits:
            assert text.count(old) == 1, f'{name}: the case no longer matches {rel}'
            text = text.replace(old, new)
        open(path, 'w', encoding='utf-8').write(text)
        r = run()
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} broken copies passed the check')
print(f'{len(CASES)} broken copies rejected')
