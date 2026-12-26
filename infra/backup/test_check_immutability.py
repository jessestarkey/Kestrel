"""Prove check_immutability.py rejects a broken immutability register. RC-2.3.1.

Each case edits a copy of immutability.yaml, jobs.yaml, the Contingency Plan, or the
Arizona store's OpenTofu, and expects the check to fail for its own reason.
Run from the repository root: python infra/backup/test_check_immutability.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PATHS = {'register': os.path.join(HERE, 'immutability.yaml'),
         'jobs': os.path.join(HERE, 'jobs.yaml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'),
         'store': os.path.join(ROOT, 'infra', 'landing-zone', 'backup', 'main.tf')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in PATHS.items()}
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a repository with no entry': ('register', '  dc-hardened:\n', '  dc-hardened-old:\n', 'no entry in immutability.yaml'),
    'a store with no entry': ('register', '  confluence-shared-home:\n', '  confluence-home:\n', 'with no entry in immutability.yaml'),
    'a mode that is neither': ('register', '    mode: compliance\n    mechanism: StorageGRID', '    mode: legal-hold\n    mechanism: StorageGRID', 'compliance or governance'),
    'a governance copy with no reason': ('register', "    why: The data center's fast-restore copy.", "    reason: The data center's fast-restore copy.", 'says why'),
    'a lock the code does not hold': ('register', 'text: "immutableStorage/runAsSuperUser/action"', 'text: "immutableStorage/lock/action"', 'lock setting is not in'),
    'no compliance-mode copy off site': ('jobs', '    targets: [alt-hardened, alt-objectlock, azure-arizona]', '    targets: [alt-hardened, azure-arizona]', 'off-site repository in compliance mode'),
    'a bucket with default retention': ('register', '      default_retention: none\n', '      default_retention: 365 days\n', 'no default retention'),
    'a bucket on a Cloud Storage Pool': ('register', 'cloud_storage_pool: false', 'cloud_storage_pool: true', 'compliant ILM rule'),
    "a writer key outside dual control": ('register', '      writer: { tenant_user: kestrel-veeam-copy, safe: KESTREL-Backup }', '      writer: { tenant_user: kestrel-veeam-copy, safe: KESTREL-BackupOps }', 'dual control safe'),
    'an unlocked shared home policy': ('store', '["4h"].immutable_days\n  locked                                = true\n', '["4h"].immutable_days\n  locked                                = false\n', "shared home's container policy must be locked"),
    'an unlocked service container policy': ('store', '[each.value].immutable_days\n  locked                                = true\n', '[each.value].immutable_days\n  locked                                = false\n', "every other job's container policy must be locked"),
    'a service container policy shorter than its objective': ('store', 'local.policies[each.value].immutable_days', '30', "every other job's container policy must be locked"),
    'blob soft delete turned on': ('store', '    container_delete_retention_policy {', '    delete_retention_policy {\n      days = 7\n    }\n    container_delete_retention_policy {', 'soft delete must stay off'),
    'the lock action on the writer role': ('store', '      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action",\n',
                                           '      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action",\n      "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/immutableStorage/runAsSuperUser/action",\n', 'only the Veeam immutability role'),
    'the lock action granted on the account': ('store', '  scope              = azurerm_storage_container.veeam.id\n  role_definition_id = azurerm_role_definition.veeam_immutability',
                                               '  scope              = azurerm_storage_account.backup.id\n  role_definition_id = azurerm_role_definition.veeam_immutability', 'on its own container'),
    'a lock period the plan does not state': ('cp', '| Seven days (`7d`) | 28 days |', '| Seven days (`7d`) | 30 days |', 'does not state its 28-day lock'),
    'a copy the plan lists in the wrong mode': ('cp', '| `azure-arizona` | US Gov Arizona | Version-level immutability, with unlocked per-version policies only Veeam\'s application can change | Governance |',
                                                '| `azure-arizona` | US Gov Arizona | Version-level immutability, with unlocked per-version policies only Veeam\'s application can change | Compliance |', 'in governance mode'),
    'a proof with no cadence': ('register', '  cadence: quarterly, and after any change to a repository or its lock\n', '', 'names no cadence'),
}
check = os.path.join(HERE, 'check_immutability.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) == 1, f'{name}: the case no longer matches its file'
    with tempfile.TemporaryDirectory() as tmp:
        files = {k: os.path.join(tmp, os.path.basename(p)) for k, p in PATHS.items()}
        for k, path in files.items():
            with open(path, 'w', encoding='utf-8') as f:
                f.write(ORIG[k].replace(old, new) if k == which else ORIG[k])
        env = dict(os.environ, BACKUP_JOBS=files['jobs'], BACKUP_CP=files['cp'], BACKUP_STORE_TF=files['store'])
        r = subprocess.run([sys.executable, check, files['register']], capture_output=True, text=True, env=env)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
if failed:
    sys.exit(f'{len(failed)} broken cases passed the check or failed for another reason')
print(f'{len(CASES)} broken cases rejected, each for its own reason')
