"""Prove check_object_store.py rejects broken bucket protection. SAR-2030-004.

Each case edits a copy of the object store register, the storage baseline, or the
Contingency Plan, and expects the check to fail for its own reason. The copies sit in a
temporary folder outside the repository, removed even if the run is stopped.
Run from the repository root: python infra/backup/test_check_object_store.py
"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = {'register': os.path.join(HERE, 'object-store.yaml'),
         'storage': os.path.join(ROOT, 'infra', 'storage', 'baselines.yaml'),
         'cp': os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md')}
ORIG = {k: open(p, encoding='utf-8').read() for k, p in FILES.items()}
ENV = {'storage': 'BACKUP_STORAGE', 'cp': 'BACKUP_CP'}
TRAINING = '  - bucket: kestrel-ml-training\n    system: Training and experimentation\n'
# Each case is (file, text to replace, its replacement, a phrase the failure must contain).
CASES = {
    'a zone bucket with no entry': ('register', TRAINING, '  - bucket: kestrel-ml-scratch\n    system: Training and experimentation\n', 'kestrel-ml-training: a data lake zone bucket with no protection entry'),
    'a bucket the baseline does not define': ('register', TRAINING, '  - bucket: kestrel-ml-scratch\n    system: Training and experimentation\n', 'kestrel-ml-scratch: not a zone bucket'),
    'a system not in the baseline': ('register', TRAINING, '  - bucket: kestrel-ml-training\n    system: Training scratch\n', 'which is not a system in the coverage baseline'),
    'a bucket under the wrong system': ('register', TRAINING, '  - bucket: kestrel-ml-training\n    system: Mission data lake\n', 'which Mission data lake does not cover'),
    'a governance-mode lock': ('register', "    system: Mission data lake\n    object_lock: { mode: compliance, default_retention_days: 365 }\n    versioning: true\n    ilm: { rule: kestrel-two-sites, copies: 2, placement: [data center storage nodes, alternate site storage nodes], ingest: dual commit }\n    why: Payload Vendor A",
                               "    system: Mission data lake\n    object_lock: { mode: governance, default_retention_days: 365 }\n    versioning: true\n    ilm: { rule: kestrel-two-sites, copies: 2, placement: [data center storage nodes, alternate site storage nodes], ingest: dual commit }\n    why: Payload Vendor A", 'compliance-mode S3 Object Lock'),
    'a lock shorter than the policy': ('register', 'default_retention_days: 28 }', 'default_retention_days: 7 }', "shorter than its 7d policy's 28"),
    'a copy on one site only': ('register', "    object_lock: { mode: compliance, default_retention_days: 28 }\n    versioning: true\n    ilm: { rule: kestrel-two-sites, copies: 2, placement: [data center storage nodes, alternate site storage nodes]",
                                "    object_lock: { mode: compliance, default_retention_days: 28 }\n    versioning: true\n    ilm: { rule: kestrel-two-sites, copies: 2, placement: [data center storage nodes, data center storage nodes]", 'must keep a copy on each site'),
    'no restore for a lost grid': ('register', '  lost_grid: The grid rebuilt', '  lost_grid_note: The grid rebuilt', 'for lost grid'),
    'a plan that does not link the file': ('cp', 'infra/backup/object-store.yaml', 'infra/backup/object-store', 'does not link the object store protection'),
}
check = os.path.join(HERE, 'check_object_store.py')
failed = []
for name, (which, old, new, expect) in CASES.items():
    assert ORIG[which].count(old) >= 1, f'{name}: the case no longer matches its file'
    tmp = tempfile.mkdtemp()
    try:
        paths = {k: os.path.join(tmp, os.path.basename(p)) for k, p in FILES.items()}
        for key, path in paths.items():
            open(path, 'w', encoding='utf-8').write(ORIG[key].replace(old, new) if key == which else ORIG[key])
        env = dict(os.environ, **{v: paths[k] for k, v in ENV.items()})
        r = subprocess.run([sys.executable, check, paths['register']], capture_output=True, text=True, env=env)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = r.returncode != 0 and expect in r.stdout
    failed += [] if ok else [name]
    print(f"{'rejected' if ok else 'ACCEPTED'}: {name}" + ('' if ok else '\n' + r.stdout + r.stderr))
r = subprocess.run([sys.executable, check], capture_output=True, text=True)
if r.returncode != 0:
    failed.append('the real register')
    print('REJECTED: the real register\n' + r.stdout)
if failed:
    sys.exit(f'{len(failed)} cases gave the wrong result')
print(f'{len(CASES)} broken cases rejected, each for its own reason, and the real register passes')
