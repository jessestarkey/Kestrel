"""Prove the storage baseline check and the bucket policy comparison reject broken input.

Each check case edits a copy of baselines.yaml and runs check.py on the copy. The
comparison cases run verify_bucket_policies.py against saved policies, one matching set
and one with a widened grant.
Run from the repository root: python infra/storage/test_check.py
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = open(os.path.join(HERE, 'baselines.yaml'), encoding='utf-8').read()
CASES = {
    'a storage service left out': ('  services: [confluence-shared-home, evidence-repository, backup-store]\n',
                                   '  services: [confluence-shared-home, evidence-repository]\n'),
    'a logging definition no platform class holds': ('    policies: [kestrel-log-storage-blob, kestrel-log-storage-file,',
                                                     '    policies: [kestrel-log-keyvault, kestrel-log-storage-file,'),
    'a public access definition that does not exist': ('kestrel-storage-cross-tenant-replication-disabled]',
                                                       'kestrel-storage-replication-off]'),
    'database logs that reach Splunk through nothing': ('    reaches_splunk_through: security-export\n\non_premises_storage',
                                                        '    reaches_splunk_through: none\n\non_premises_storage'),
    'a grid setting with no reason': ('      why: A platform service would copy zone data past the bucket policy\n', ''),
    'a grid with no audit setting': ('    - setting: Audit\n', '    - setting: Auditing\n'),
    'a zone that admits the other vendor': ('        - { principal: mt1-workloads, access: write }\n        - { principal: data-team, access: write }\n        - { principal: ml-training, access: released, prefix: released-for-training/ }',
                                            '        - { principal: mt1-workloads, access: write }\n        - { principal: mt2-workloads, access: read }\n        - { principal: data-team, access: write }\n        - { principal: ml-training, access: released, prefix: released-for-training/ }'),
    'a training read of a whole mission zone': ('        - { principal: mt2-workloads, access: write }\n        - { principal: data-team, access: write }\n        - { principal: ml-training, access: released, prefix: released-for-training/ }',
                                                '        - { principal: mt2-workloads, access: write }\n        - { principal: data-team, access: write }\n        - { principal: ml-training, access: read }'),
    'a catalog scan that can write': ('        - { principal: training-raw, access: write, prefix: raw/ }\n        - { principal: catalog-scan, access: read }',
                                      '        - { principal: training-raw, access: write, prefix: raw/ }\n        - { principal: catalog-scan, access: write }'),
    'the ML Team reading frames before person review': ('        - { principal: ml-training, access: read, prefix: lakefs/ }\n',
                                                        '        - { principal: ml-training, access: read }\n'),
    'a training zone with no raw review prefix': ('        - { principal: training-raw, access: write, prefix: raw/ }\n', ''),
    'a data lake segment with no zone': ('    - segment: dc-shared-reports\n', '    - segment: dc-app-hosts\n'),
    'a database engine with no STIG': ('    stig: DISA Microsoft SQL Server 2022 Instance and Database STIGs\n', '    stig: Vendor defaults\n'),
    'a database engine with no audit': ('    audit: pgaudit records DDL and role changes, and every connection and disconnection is logged to the host\'s journal for the forwarders\n', ''),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'baselines.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches baselines.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")

    # The comparison: a matching set passes, and a widened grant or a missing policy fails.
    deployed = os.path.join(tmp, 'deployed')
    shutil.copytree(os.path.join(HERE, 'bucket-policies'), deployed)
    verify = [sys.executable, os.path.join(HERE, 'verify_bucket_policies.py'), os.path.join(tmp, 'out', 'result.json'), '--deployed', deployed]
    if subprocess.run(verify, capture_output=True, text=True).returncode != 0:
        failed.append('matching deployed policies')
    print('accepted: matching deployed policies')
    p = os.path.join(deployed, 'kestrel-mt1-data-lake.json')
    body = json.load(open(p, encoding='utf-8'))
    body['Statement'][0]['Action'].append('s3:DeleteObject')
    json.dump(body, open(p, 'w', encoding='utf-8'))
    for name in ('a widened deployed grant', 'a bucket with no deployed policy'):
        r = subprocess.run(verify, capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
        if os.path.exists(p):
            os.remove(p)

if failed:
    sys.exit(f'{len(failed)} broken cases passed: ' + ', '.join(failed))
print(f'{len(CASES) + 2} broken cases rejected, and matching policies accepted')
