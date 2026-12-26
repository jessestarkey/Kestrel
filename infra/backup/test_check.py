"""Prove check.py rejects a broken backup coverage baseline.

Each case edits a copy of coverage.yaml, policies.yaml, jobs.yaml, or the Contingency
Plan, and expects the check to fail for its own reason.
Run from the repository root: python infra/backup/test_check.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')
ORIG = {'baseline': open(os.path.join(HERE, 'coverage.yaml'), encoding='utf-8').read(),
        'policies': open(os.path.join(HERE, 'policies.yaml'), encoding='utf-8').read(),
        'jobs': open(os.path.join(HERE, 'jobs.yaml'), encoding='utf-8').read(),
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
    'a frequency slower than the recovery point': ('baseline', '    frequency: every 15 minutes\n    full: daily\n    retention: 35 days, 1 year in the immutable copy\n    status: in-place\n    in_place_since: 2030-02-21\n    workstream: unsupported',
                                                   '    frequency: hourly\n    full: daily\n    retention: 35 days, 1 year in the immutable copy\n    status: in-place\n    in_place_since: 2030-02-21\n    workstream: unsupported', 'cannot meet'),
    'a frequency the baseline does not define': ('baseline', '    mechanism: Veeam image backup of each host\n    frequency: daily\n', '    mechanism: Veeam image backup of each host\n    frequency: nightly\n', 'not one the baseline defines'),
    'HSM keys with no standby HSM': ('baseline', '    hsm_keys: standby nShield at the alternate site\n', '', 'no standby nShield'),
    'HSM key material sent to Veeam': ('baseline', 'HSM key material goes only to the standby nShield at the alternate site, wrapped, and never into Veeam.',
                                       'HSM key material is backed up by Veeam with the rest.', 'sends HSM key material'),
    'a status that is not allowed': ('baseline', '    status: in-place\n    in_place_since: 2030-02-21\n    workstream: unsupported', '    status: done\n    in_place_since: 2030-02-21\n    workstream: unsupported', 'is not in-place'),
    'a gap with no owner': ('baseline', '    status: in-place\n    in_place_since: 2030-02-21\n    workstream: unsupported', '    status: gap\n    gap: { disposition: protect, due: 2028-12-31 }\n    in_place_since: 2030-02-21\n    workstream: unsupported', 'needs an owner'),
    'a gap left open past its date': ('baseline', '    status: in-place\n    in_place_since: 2030-02-21\n    workstream: unsupported',
                                      '    status: gap\n    gap: { owner: Platform Team, disposition: protect, due: 2027-12-01 }\n    in_place_since: 2030-02-21\n    workstream: unsupported', 'still open'),
    'an in-place claim the code does not hold': ('baseline', 'retention_days, "policies[var.tags[\\"recovery-objective\\"]]"]}\n  - name: Documentation platform shared home',
                                                 'retention_days, "policies[var.tags[\\"recovery\\"]]"]}\n  - name: Documentation platform shared home', 'does not hold'),
    'a verified setting on a planned entry': ('baseline', '    retention: 90 days of soft delete\n    status: in-place\n', '    retention: 90 days of soft delete\n    status: planned\n', 'not in-place'),
    'a policy set missing an objective': ('policies', '  7d:\n', '  7days:\n', 'but the objectives are'),
    'a policy schedule the plan does not state': ('policies', '    schedule: Daily\n', '    schedule: Nightly\n', 'schedule differs'),
    'a retention the plan does not state': ('policies', '    retention: { daily: 7, weekly: 4 }', '    retention: { daily: 7, weekly: 8 }', 'does not state'),
    'an immutable period shorter than retention': ('policies', '    immutable_days: 28', '    immutable_days: 7', 'shorter than its retention'),
    'a job for a system the baseline lacks': ('jobs', '    system: Data center DNS', '    system: Data centre DNS', 'not a system in the baseline'),
    'a job slower than its policy': ('jobs', '    schedule_minutes: 15\n    full: daily\n    repository: dc-hardened\n    note: The standby directory',
                                     '    schedule_minutes: 60\n    full: daily\n    repository: dc-hardened\n    note: The standby directory', 'slower than'),
    'a job with the wrong full backup': ('jobs', '    schedule_minutes: 15\n    full: daily\n    repository: dc-hardened\n    note: The standby directory',
                                         '    schedule_minutes: 15\n    full: weekly\n    repository: dc-hardened\n    note: The standby directory', 'full backup'),
    'a job on a group the inventory lacks': ('jobs', '    group: cyberark_vaults', '    group: cyberark_vault', 'does not exist'),
    'a copy to an undefined repository': ('jobs', '    targets: [alt-hardened, alt-objectlock, azure-arizona]', '    targets: [alt-hardened, alt-objectlock, azure-texas]', 'does not define'),
    'a copy of a job that does not exist': ('jobs', 'sources: [dc-directory,', 'sources: [dc-directories,', 'copies job'),
    'HSM key files left in the backup': ('jobs', '    exclude: [C:\\ProgramData\\nCipher\\Key Management Data\\local]\n', '', 'without excluding'),
    'a manifest whose schedule differs': ('jobs', 'confluence/backup.yaml\n    schedule_minutes: 15\n', 'confluence/backup.yaml\n    schedule_minutes: 5\n', 'its manifest runs every 15'),
    'a service job with no settings file': ('jobs', '    settings: infra/backup/services/gitlab.yaml\n', '    settings: infra/backup/services/gitlab.yml\n', 'names no settings file'),
    'a service job reading another job\'s settings': ('jobs', '    settings: infra/backup/services/gitlab.yaml\n', '    settings: infra/backup/services/artifactory.yaml\n', "is for job 'artifactory'"),
    'a service job whose settings run less often': ('jobs', 'services/jira-database.yaml\n    schedule_minutes: 15\n', 'services/jira-database.yaml\n    schedule_minutes: 1\n', 'less often than its 1'),
    'a service job whose full backup differs': ('jobs', 'services/gitlab.yaml\n    schedule_minutes: 15\n    full: daily\n', 'services/gitlab.yaml\n    schedule_minutes: 15\n    full: weekly\n', 'its settings take a daily full backup, not weekly'),
    'a service job writing to another store': ('jobs', '    store: { storage_account: stkestrelbackupaz, container: gitlab }\n', '    store: { storage_account: stkestrelbackupaz, container: gitlab-copy }\n', 'its settings write to'),
    'a service job under an identity that cannot write': ('jobs', '    identity: gitlab-backup\n', '    identity: artifactory-backup\n', 'may not write to container gitlab'),
    'a job on a platform the check does not know': ('jobs', '    platform: service\n    settings: infra/backup/services/gitlab.yaml\n', '    platform: appliance\n    settings: infra/backup/services/gitlab.yaml\n', 'is not veeam, kubernetes, or service'),
    'a Contingency Plan that does not point to the baseline': ('cp', 'blob/main/infra/backup/coverage.yaml)', 'blob/main/infra/backup/)', 'does not point'),
}
check = os.path.join(HERE, 'check.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        paths = {k: os.path.join(tmp, f) for k, f in (('baseline', 'coverage.yaml'), ('policies', 'policies.yaml'), ('jobs', 'jobs.yaml'), ('cp', 'Contingency-Plan.md'))}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, BACKUP_CP=paths['cp'], BACKUP_POLICIES=paths['policies'], BACKUP_JOBS=paths['jobs'])
        r = subprocess.run([sys.executable, check, paths['baseline']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
