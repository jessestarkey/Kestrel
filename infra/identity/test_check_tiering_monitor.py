"""Prove check_tiering_monitor.py rejects a broken tier model or detection file.

Each case edits a copy of privileged.yaml or admin-tiering.yaml and runs the check on it.
Run from the repository root: python infra/identity/test_check_tiering_monitor.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
POL = os.path.join(HERE, 'privileged.yaml')
DET = os.path.join(ROOT, 'infra', 'splunk', 'detections', 'admin-tiering.yaml')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')

CASES = {
    'a tier with no prefix': ('pol', '    account_prefix: t1-\n', ''),
    'two tiers sharing a prefix': ('pol', '    account_prefix: t1-\n', '    account_prefix: t0-\n'),
    'a Tier 0 group missing from the inventory': ('pol', 'veeam_backup_servers, cyberark_vaults]', 'veeam_backup_servers, cyberark_vaults, tier0_ghosts]'),
    'Tier 0 hosts without the domain controllers': ('pol', '    host_groups: [domain_controllers, ', '    host_groups: ['),
    'a sign-in detection on the wrong device prefix': ('det', 'NOT DeviceDetail.displayName="KPAW-*"', 'NOT DeviceDetail.displayName="KPA-*"'),
    'no detection for Tier 1 sign-ins': ('det', 'UserPrincipalName="t1-*"\n', 'UserPrincipalName="adm-*"\n'),
    'no detection for Tier 0 logons outside Tier 0': ('det', '| where isnull(tier)', '| where isnotnull(tier)'),
    'no detection for lower-tier logons at Tier 0': ('det', '| where tier="tier0"', '| where tier="tier1"'),
    'a tiering detection at medium severity': ('det', '    severity: high\n    security_domain: access\n    schedule: "*/15 * * * *"\n    earliest: -20m\n    suppress_fields: [UserPrincipalName]',
                                              '    severity: medium\n    security_domain: access\n    schedule: "*/15 * * * *"\n    earliest: -20m\n    suppress_fields: [UserPrincipalName]'),
    'a description that does not rotate the credential': ('det', 'and the credential is rotated.', 'and the case is closed.'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    pol, det = os.path.join(tmp, 'privileged.yaml'), os.path.join(tmp, 'admin-tiering.yaml')
    for name, (which, old, new) in CASES.items():
        texts = {'pol': read(POL), 'det': read(DET)}
        assert texts[which].count(old) == 1, f'{name}: the case no longer matches'
        texts[which] = texts[which].replace(old, new)
        open(pol, 'w', encoding='utf-8').write(texts['pol'])
        open(det, 'w', encoding='utf-8').write(texts['det'])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_tiering_monitor.py'), pol, det], capture_output=True, text=True)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if r.returncode == 0:
            failed.append(name)
if failed:
    sys.exit(f'{len(failed)} broken files passed the check')
print(f'{len(CASES)} broken files rejected')
