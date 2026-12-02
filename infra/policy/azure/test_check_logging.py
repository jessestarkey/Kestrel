"""Prove check_logging.py rejects logging coverage with a gap.

Each case edits a copy of the logging initiative and runs the check on the copy.
Run from the repository root: python infra/policy/azure/test_check_logging.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INIT = json.load(open(os.path.join(HERE, 'initiatives', 'kestrel-resource-logging.json'), encoding='utf-8'))
CASES = ['kestrel-log-sql-auditing', 'kestrel-log-keyvault', 'kestrel-log-aks-audit', 'kestrel-log-storage-blob',
         'kestrel-log-api-management', 'kestrel-log-workspace']

failed = []
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'initiative.json')
    for name in CASES:
        broken = json.loads(json.dumps(INIT))
        broken['properties']['policyDefinitions'] = [r for r in broken['properties']['policyDefinitions'] if r['policyDefinitionName'] != name]
        assert len(broken['properties']['policyDefinitions']) < len(INIT['properties']['policyDefinitions']), name
        json.dump(broken, open(path, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_logging.py'), path], capture_output=True, text=True)
        if r.returncode == 0:
            failed.append(name)
        print(f"{'rejected' if r.returncode else 'ACCEPTED'}: an initiative without {name}")
if failed:
    sys.exit(f'{len(failed)} gaps passed the check')
print(f'{len(CASES)} gaps rejected')
