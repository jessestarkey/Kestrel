"""Prove check_attack_surface.py rejects an attack surface file that breaks a rule.

Each case edits a copy of attack-surface.yaml in a temporary directory beside a copy of
the review template, and expects the check to fail.
Run from the repository root: python infra/network/test_check_attack_surface.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'attack-surface.yaml'), encoding='utf-8').read()
CASES = {
    'a real address as a seed': ('      addresses: [203.0.113.10/32]\n', '      addresses: [8.8.8.0/24]\n'),
    'a documentation address that is not the access point': ('      addresses: [203.0.113.10/32]\n', '      addresses: [203.0.113.0/24]\n'),
    'another domain as a seed': ('      domains: [kestrel.mil]\n', '      domains: [kestrel.mil, example.com]\n'),
    'a leak perimeter on another domain': ('      email_domains: [kestrel.mil]\n', '      email_domains: [example.com]\n'),
    'an API host the firewall does not allow': ('    api: https://api.gitguardian.com\n', '    api: https://api.eu1.gitguardian.com\n'),
    'a class on a tier the VPMP lacks': ('    tier: 3-day\n', '    tier: 7-day\n'),
    'a class owned by no SIP team': ('    owner: Security Team\n    tier: 3-day-triage\n', '    owner: The CSSP\n    tier: 3-day-triage\n'),
    'a leaked credential on a slow tier': ('    tier: 3-day-triage\n', '    tier: 14-day\n'),
    'a leaked credential revoked slowly': ('    revoke_within_hours: 24\n', '    revoke_within_hours: 72\n'),
    'a token the job does not mount': ('    token_secret: exposure-asm-token\n', '    token_secret: exposure-asm-key\n'),
    'a schedule the CronJob does not run': ('cron: "40 * * * *"', 'cron: "40 3 * * *"'),
    'no escalation': ('  escalate_to: ISSM\n', ''),
    'a quarterly review': ('cadence: monthly', 'cadence: quarterly'),
    'new subscriptions left at the root': ('    value: quarantine-unsanctioned\n', '    value: tenant-root\n'),
    'subscriptions allowed in': ('  - setting: Subscriptions entering the directory\n    value: Allow no users\n', '  - setting: Subscriptions entering the directory\n    value: Allow all users\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    shutil.copytree(os.path.join(HERE, 'attack-surface-reviews'), os.path.join(tmp, 'attack-surface-reviews'))
    path = os.path.join(tmp, 'attack-surface.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches attack-surface.yaml'
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_attack_surface.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken attack surface files passed the check')
print(f'{len(CASES)} broken attack surface files rejected')
