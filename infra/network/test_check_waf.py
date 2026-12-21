"""Prove check_waf.py rejects a register that breaks one of its rules.

Each case edits a copy of waf.yaml and runs the check on the copy. The Detection cases
start their tuning on the demo clock's date, so only the case that moves it back is past
its window.
Run from the repository root: python infra/network/test_check_waf.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check_waf.py')
CLOCK = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
ORIG = open(os.path.join(HERE, 'waf.yaml'), encoding='utf-8').read()
TUNING = f'    mode: Detection\n    detection_since: {CLOCK}\n    ceiling_per_minute: 5000\n    methods: [GET, HEAD, POST]\n    blocked_paths: []\n    sign_in_paths: [/signin-oidc]\n  workbench:'
PROXY = '  access-proxy:\n    mode: Prevention\n'
CASES = {
    'an application the edge fronts left out': (PROXY, '  access-proxyy:\n    mode: Prevention\n'),
    'the old OWASP rule set': ('  type: Microsoft_DefaultRuleSet\n', '  type: OWASP\n'),
    'an older default rule set': ('  version: "2.1"\n', '  version: "1.0"\n'),
    'body inspection off': ('  request_body_check: true\n', '  request_body_check: false\n'),
    'body size not enforced': ('  request_body_enforcement: true\n', '  request_body_enforcement: false\n'),
    'a body larger than what is inspected': ('  max_request_body_size_in_kb: 128\n', '  max_request_body_size_in_kb: 1024\n'),
    'an upload limit past the gateway maximum': ('  file_upload_limit_in_mb: 100\n', '  file_upload_limit_in_mb: 5000\n'),
    'a tuning window past 30 days': ('  max_detection_days: 30\n', '  max_detection_days: 60\n'),
    'TRACE accepted': ('    methods: [GET, POST]\n', '    methods: [GET, POST, TRACE]\n'),
    'no methods named': ('    methods: [GET, POST]\n', '    methods: []\n'),
    'a blocked path without its slash': ('    blocked_paths: [/admin/]\n', '    blocked_paths: [admin/]\n'),
    'an unknown mode': (PROXY, '  access-proxy:\n    mode: Off\n'),
    'no bot rule set': ('  type: Microsoft_BotManagerRuleSet\n', '  type: None\n'),
    'an older bot rule set': ('  version: "1.1"\n', '  version: "1.0"\n'),
    'a sign-in limit above its ceiling': ('  requests_per_minute: 20\n', '  requests_per_minute: 90\n'),
    'sign-in paths left out': ('    sign_in_paths: [/.pomerium/]\n', ''),
    'no sign-in paths with no reason': ('    no_sign_in: Partner systems', '    reason: Partner systems'),
    'a sign-in path without its slash': ('    sign_in_paths: [/.pomerium/]\n', '    sign_in_paths: [.pomerium/]\n'),
    'Detection with no start date': ('    mode: Prevention\n    ceiling_per_minute: 5000\n    methods: [GET, HEAD, POST]\n    blocked_paths: []\n    sign_in_paths: [/signin-oidc]\n  workbench:',
                                     '    mode: Detection\n    ceiling_per_minute: 5000\n    methods: [GET, HEAD, POST]\n    blocked_paths: []\n    sign_in_paths: [/signin-oidc]\n  workbench:'),
    'Detection past its window': ('    mode: Prevention\n    ceiling_per_minute: 5000\n    methods: [GET, HEAD, POST]\n    blocked_paths: []\n    sign_in_paths: [/signin-oidc]\n  workbench:',
                                  TUNING.replace(CLOCK, '2020-01-01')),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'waf.yaml')
    tuning = ORIG.replace('    mode: Prevention\n    ceiling_per_minute: 5000\n    methods: [GET, HEAD, POST]\n    blocked_paths: []\n    sign_in_paths: [/signin-oidc]\n  workbench:', TUNING)
    for name, text in (('the unbroken register', ORIG), ('a policy tuning within its window', tuning)):
        open(path, 'w', encoding='utf-8').write(text)
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f'{name} fails the check:\n{r.stdout}')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches waf.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
