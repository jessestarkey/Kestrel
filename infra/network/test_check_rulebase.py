"""Prove check_rulebase.py rejects a rule base that breaks a rule.

Each case edits a copy of rulebase.yaml and expects the check to fail. The check reads
the system description and the spoke files from the repository, so the copy runs in
place of the real file. Run from the repository root: python infra/network/test_check_rulebase.py
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'rulebase.yaml')
ORIG = open(PATH, encoding='utf-8').read()
CASES = {
    'an allow rule citing no flow': ('    flows: [F27]\n', '    flows: []\n'),
    'a flow that does not exist': ('    flows: [F32]\n', '    flows: [F99]\n'),
    'dev/test reaching production': ('    to: [ml-devtest]\n    source: [mt1-devtest, mt2-devtest]', '    to: [ml-prod]\n    source: [mt1-devtest, mt2-devtest]'),
    'a rule crossing the mission teams': ('    from: [mt1-devtest, mt2-devtest]\n    to: [ml-devtest]', '    from: [mt1-devtest]\n    to: [mt2-devtest]'),
    'open egress with no URL category': ('    url_category: kestrel-package-sources\n', ''),
    'an allow open at both ends': ('    source: [plat-prod-runners]\n    destination: [plat-devtest, ml-devtest, mt1-devtest, mt2-devtest]', '    source: [any]\n    destination: [any]'),
    'a missing final deny': ("  - name: deny-everything-else\n    flows: []\n    from: [any]\n    to: [any]\n    source: [any]\n    destination: [any]\n    applications: [any]\n    action: deny\n", ''),
    'a spoke address that does not match its file': ('  mt2-prod: 10.20.160.0/20', '  mt2-prod: 10.20.176.0/20'),
    'a management network sending more than logs': ('    applications: [ssl]\n    services: [kestrel-syslog-tls]\n    action: allow\n\n  # The vulnerability scanners.', '    applications: [ssl, ssh]\n    services: [kestrel-syslog-tls]\n    action: allow\n\n  # The vulnerability scanners.'),
    'a log rule left on application-default': ('    services: [kestrel-syslog-tls]\n    action: allow\n\n  # The vulnerability scanners.', '    action: allow\n\n  # The vulnerability scanners.'),
    'a Splunk listener port the log services miss': ('kestrel-syslog-tls: { protocol: tcp, port: "6514-6519" }', 'kestrel-syslog-tls: { protocol: tcp, port: "6514-6515" }'),
    'an undefined service': ('    destination: [dc-security-monitoring]\n    applications: [ssl]\n    services: [kestrel-syslog-tls, kestrel-splunk-forwarding, kestrel-splunk-hec, kestrel-contrast-agent]\n    action: allow\n\n  # One data center', '    destination: [dc-security-monitoring]\n    applications: [ssl]\n    services: [kestrel-syslog-tls, kestrel-splunk-s2s, kestrel-splunk-hec, kestrel-contrast-agent]\n    action: allow\n\n  # One data center'),
    'a connection into a management network': ('    source: [hub-management, dc-oob-management, alt-oob-management]\n    destination: [dc-security-monitoring]', '    source: [dc-security-monitoring]\n    destination: [dc-oob-management]'),
    'an undefined zone': ('    to: [alternate-site]\n', '    to: [alternate]\n'),
}

failed = []
backup = PATH + '.orig'
shutil.copy(PATH, backup)
try:
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches rulebase.yaml'
        open(PATH, 'w', encoding='utf-8', newline='\n').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_rulebase.py')], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
finally:
    shutil.move(backup, PATH)
if failed:
    sys.exit(f'{len(failed)} broken rule bases passed the check')
print(f'{len(CASES)} broken rule bases rejected')
