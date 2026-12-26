"""Prove binding.py rejects broken binding rules and reports every unbound resource. RC-1.5.1 and RC-1.5.2.

Each check case edits a copy of binding.yaml, policies.yaml, the inventory, or the
Contingency Plan, and expects the check to fail for its own reason. The report cases bind
the notional asset export in fixtures/ and expect each resource sorted correctly.
Run from the repository root: python infra/backup/test_binding.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'rules': os.path.join(HERE, 'binding.yaml'), 'policies': os.path.join(HERE, 'policies.yaml'),
       'inventory': os.path.join(ROOT, 'infra', 'ansible', 'inventories', 'datacenter', 'hosts.yml'),
       'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(v, encoding='utf-8').read() for k, v in SRC.items()}
ENV = {'rules': 'BINDING_RULES', 'policies': 'BACKUP_POLICIES', 'inventory': 'BINDING_INVENTORY', 'cp': 'BACKUP_CP'}
CASES = {
    'a policy with no guarantee': ('policies', '    guarantees: Every system on this policy can be restored to the previous day\'s copy, from', '    guarantee: Every system on this policy can be restored to the previous day\'s copy, from', 'no guarantee'),
    'a guarantee the plan does not state': ('cp', '| Policy `7d` | Every system on this policy can be restored to the previous day\'s copy for a week',
                                            '| Policy `7d` | Every system on this policy can be restored to the previous day\'s copy for a month', 'does not state its guarantee'),
    'a fourth policy with no objective': ('policies', '  7d:\n', '  30d:\n    guarantees: x\n    captures: [data]\n    schedule: Weekly\n    schedule_minutes: 10080\n    full: weekly\n    retention: { weekly: 4 }\n    immutable_days: 28\n  7d:\n', 'but the objectives are'),
    'a mechanism whose code does not hold it': ('rules', "'backup_retention_days         = local.backup_retention_days'", "'backup_retention_days         = 35'", 'does not hold'),
    'a planned mechanism past its date': ('rules', '    due: 2030-06-30', '    due: 2027-12-31', 'clock has not passed'),
    'a rule naming no mechanism': ('rules', '  - { type: microsoft.containerservice/managedclusters, mechanism: rebuilt-from-code }', '  - { type: microsoft.containerservice/managedclusters, mechanism: snapshots }', 'names no defined mechanism'),
    'an OpenTofu type no rule binds': ('rules', ' azurerm: [azurerm_key_vault, azurerm_key_vault_key] }', ' azurerm: [azurerm_key_vault] }', 'azurerm_key_vault_key: the OpenTofu creates it'),
    'a host no rule binds': ('rules', '  - { group: image_builders, rebuilt: "The image builder is rebuilt from code, and its images are rebuilt by the pipeline" }\n', '', 'matches no binding rule'),
    'a rule on a group the inventory lacks': ('rules', '  - { group: app_hosts, system: Data center application hosts }', '  - { group: app_servers, system: Data center application hosts }', 'names a group the inventory lacks'),
    'a rule on a system the baseline lacks': ('rules', '  - { group: postgresql_servers, system: Automation platform }', '  - { group: postgresql_servers, system: Automation platforms }', 'not in the coverage baseline'),
    'a rebuilt host with no reason': ('rules', '  - { group: kvm_hosts, rebuilt: "The hypervisors are rebuilt from their image, and each guest has its own job" }', '  - { group: kvm_hosts, rebuilt: "" }', 'neither a system nor why'),
}
script = os.path.join(HERE, 'binding.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, os.path.basename(SRC[which]))
        open(path, 'w', encoding='utf-8').write(ORIG[which].replace(old, new))
        r = subprocess.run([sys.executable, script], capture_output=True, text=True, env=dict(os.environ, **{ENV[which]: path}))
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))

# The report: each line the notional export must produce. Every bound host has a job in
# the real jobs.yaml, so the report runs on a copy without the application hosts' job, to
# show a host with nothing protecting it is still reported. SAR-2030-004.
jobs = open(os.path.join(HERE, 'jobs.yaml'), encoding='utf-8').read()
start = jobs.index('  - id: dc-app-hosts\n')
with tempfile.TemporaryDirectory() as tmp:
    gap_jobs = os.path.join(tmp, 'jobs.yaml')
    open(gap_jobs, 'w', encoding='utf-8').write(jobs[:start] + jobs[jobs.index('\n\n', start) + 2:])
    r = subprocess.run([sys.executable, script, 'report', os.path.join(HERE, 'fixtures', 'assets-export.json')], capture_output=True, text=True,
                       env=dict(os.environ, BACKUP_JOBS=gap_jobs))
for want in ('psql-kestrel-dtrack: 4h policy by postgresql-pitr', 'vm-hub-fw-01: 4h policy by rebuilt-from-code',
             'vm-mt1-analysis-01: 24h policy by azure-backup-vm (planned', 'redis-kestrel-cache: microsoft.cache/redis matches no binding rule',
             "psql-kestrel-scratch: recovery-objective tag '' names no policy", 'dc-cm-01.kestrel.mil: 24h policy by service-export',
             'dc-app-01.kestrel.mil: 24h policy by nothing yet, a coverage gap'):
    ok = r.returncode == 1 and want in r.stdout
    failed += [] if ok else [want]
    print(f"{'reported' if ok else 'MISSING'}: {want}")
if failed:
    sys.exit(f'{len(failed)} cases passed the check, failed for another reason, or were not reported')
print(f'{len(CASES)} broken cases rejected, and the export bound and reported as expected')
