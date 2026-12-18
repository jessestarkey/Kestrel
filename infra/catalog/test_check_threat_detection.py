"""Prove check_threat_detection.py rejects a register that breaks one of its rules.

Each case edits a copy of threat-detection.yaml and runs the check on the copy.
Run from the repository root: python infra/catalog/test_check_threat_detection.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'check_threat_detection.py')
ORIG = open(os.path.join(HERE, 'threat-detection.yaml'), encoding='utf-8').read()
CASES = {
    'a store left unwatched': ('  - store: confluence-shared-home\n', '  - store: confluence-shared-home-gone\n'),
    'a plan the subscriptions do not enable': ('  SqlServers: Defender for Azure SQL databases\n', '  SqlServers: Defender for Azure SQL databases\n  CosmosDbs: Defender for Azure Cosmos DB\n'),
    'a native store with an unknown plan': ('    plan: SqlServers\n', '    plan: CosmosDbs\n'),
    'a detection that does not exist': ('detections: [Defender alert on a data service, Data store permissions changed outside the pipeline]\n    data_owner: Security Team lead',
                                        'detections: [Defender alert on a data service, Data store grants changed]\n    data_owner: Security Team lead'),
    'a watched store with no data owner': ('    data_owner: Mission Team 2' + chr(39) + 's mission lead\n  - store: kestrel-ml-training', '  - store: kestrel-ml-training'),
    'a zone missing a StorageGRID detection': ('    detections: [Bulk read from a data lake zone, Data lake zone reached from a segment it does not admit, Data lake zone reached by a new identity or segment, Data store detection gone quiet]\n    data_owner: Mission Team 1',
                                               '    detections: [Bulk read from a data lake zone]\n    data_owner: Mission Team 1'),
    'elsewhere with no outcome named': ('covered_by: Application/API Logging (DE-2.4)\n', 'covered_by: Application logging\n'),
    'elsewhere mixed with native': ('  - store: service-desk\n    detection: [elsewhere]', '  - store: service-desk\n    detection: [elsewhere, native]'),
    'a threshold the DMP does not state': ('  volume_multiple: 10\n', '  volume_multiple: 5\n'),
    'a baseline the report does not keep': ('  baseline_days: 30\n', '  baseline_days: 14\n'),
    'an investigation the data owner does not join': ('  joined_by: data owner\n', '  joined_by: Security Team\n'),
    'an escalation the IRP does not list': ('  escalate_when:\n', '  escalate_when:\n    - The finding is older than a week\n'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'threat-detection.yaml')
    open(path, 'w', encoding='utf-8').write(ORIG)
    if subprocess.run([sys.executable, CHECK, path], capture_output=True).returncode:
        sys.exit('the unbroken register fails the check')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches threat-detection.yaml'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: {name}")
if failed:
    sys.exit(f'{len(failed)} broken registers passed the check')
print(f'{len(CASES)} broken registers rejected')
