"""Prove check.py rejects a broken backup coverage baseline.

Each case edits a copy of coverage.yaml, or of the Contingency Plan, and expects the
check to fail for its own reason.
Run from the repository root: python infra/backup/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')
ORIG = {'baseline': open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8').read(),
        'cp': open(CP, encoding='utf-8').read()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a resource type nothing covers': ('baseline', '  - azurerm_route_table\n', '', 'no system covers it'),
    'a resource type listed twice': ('baseline', '  - azurerm_eventhub\n', '  - azurerm_eventhub\n  - azurerm_storage_share\n', 'listed under both'),
    'a resource type the OpenTofu never creates': ('baseline', '  - azurerm_eventhub\n', '  - azurerm_eventhub\n  - azurerm_cosmosdb_account\n', 'creates no such resource'),
    'a site segment nothing covers': ('baseline', '  alt-infrastructure: The standby resolvers and time server replicate from the data center\'s, and are rebuilt from Ansible.\n', '', 'no system covers it'),
    'a segment that does not exist': ('baseline', '    segment: dc-app-hosts\n', '    segment: dc-app-host\n', 'is not a landing zone'),
    'a system slower than its segment\'s objective': ('baseline', '    recovery_objective: 4h\n    why_objective: A restored release',
                                                     '    recovery_objective: 24h\n    why_objective: A restored release', 'slower than its segment'),
    'an objective the framework does not allow': ('baseline', '    segment: dc-app-hosts\n    recovery_objective: 24h\n', '    segment: dc-app-hosts\n    recovery_objective: tier2\n', 'not one the tagging framework allows'),
    'an objective with no reason': ('baseline', '    why_objective: Every transfer from the operating sites passes through them.\n', '', 'no reason for its recovery objective'),
    'a frequency slower than the recovery point': ('baseline', '    frequency: every 15 minutes\n    full: daily\n    retention: 35 days, 1 year in the immutable copy\n    status: planned\n  - name: Artifact',
                                                   '    frequency: hourly\n    full: daily\n    retention: 35 days, 1 year in the immutable copy\n    status: planned\n  - name: Artifact', 'cannot meet'),
    'a frequency the baseline does not define': ('baseline', '    mechanism: Veeam image backup of each host\n    frequency: daily\n', '    mechanism: Veeam image backup of each host\n    frequency: nightly\n', 'not one the baseline defines'),
    'HSM keys with no standby HSM': ('baseline', '    hsm_keys: standby nShield at the alternate site\n', '', 'no standby nShield'),
    'HSM key material sent to Veeam': ('baseline', 'HSM key material goes only to the standby nShield at the alternate site, wrapped, and never into Veeam.',
                                       'HSM key material is backed up by Veeam with the rest.', 'sends HSM key material'),
    'a status that is not allowed': ('baseline', '    status: planned\n  - name: Data center DNS', '    status: done\n  - name: Data center DNS', 'is not in-place'),
    'a gap with no owner': ('baseline', '      owner: Platform Team\n', '', 'needs an owner'),
    'a gap left open past its date': ('baseline', '      due: 2028-03-31\n', '      due: 2027-12-01\n', 'still open'),
    'an in-place claim the code does not hold': ('baseline', 'has: [backup_retention_days         = 35]}\n  - name: Documentation platform shared home',
                                                 'has: [backup_retention_days         = 90]}\n  - name: Documentation platform shared home', 'does not hold'),
    'a verified setting on a planned entry': ('baseline', '    retention: 90 days of soft delete\n    status: in-place\n', '    retention: 90 days of soft delete\n    status: planned\n', 'not in-place'),
    'a Contingency Plan that does not point to the baseline': ('cp', 'blob/main/infra/backup/coverage.yaml)', 'blob/main/infra/backup/)', 'does not point'),
}
check = os.path.join(HERE, 'check.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        base, cp = os.path.join(tmp, 'coverage.yaml'), os.path.join(tmp, 'Contingency-Plan.md')
        for path, key in ((base, 'baseline'), (cp, 'cp')):
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        r = subprocess.run([sys.executable, check, base], capture_output=True, text=True, env=dict(os.environ, BACKUP_CP=cp))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
