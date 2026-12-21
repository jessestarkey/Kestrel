"""Prove spill_trace.py reaches every copy class a spill can flow into, and lists the models.

Builds one snapshot record and two AI-BOMs in a temporary directory, so the lineage case
does not depend on records the program has not yet written.
Run from the repository root: python infra/response/test_spill_trace.py
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, 'spill_trace.py')
failed = []


def run(*args):
    r = subprocess.run([sys.executable, TOOL, *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def expect(name, ok):
    if not ok:
        failed.append(name)
    print(f"{'passed' if ok else 'FAILED'}: {name}")


# A spill in a data lake zone reaches training, models, the fleet, the index, logs, and backups.
code, out = run('kestrel-mt2-data-lake')
for cls in ('data-lake', 'training', 'models', 'onboard-models', 'report-index', 'prompt-and-security-logs', 'collaboration', 'endpoints', 'backups'):
    expect(f'a data lake spill reaches {cls}', code == 0 and f'. {cls}: ' in out)
expect('the worksheet names both release authorities', 'Release needs: PSO and AO' in out)
expect('the worksheet names the IL6 enclave outside the boundary', "IL6 enclave's security office" in out)

# A spill in a prompt reaches only the logs and backups, never the data lake.
code, out = run('prompt-and-security-logs')
expect('a prompt spill reaches backups', code == 0 and '. backups: ' in out)
expect('a prompt spill does not reach the data lake', '. data-lake: ' not in out)

# Every class is listed once, even though the fleet feeds back into the data lake.
code, out = run('onboard-models')
expect('a loop through the fleet lists each class once', code == 0 and out.count('. data-lake: ') == 1 and out.count('. onboard-models: ') == 1)

# An unknown start is refused rather than given an empty worksheet.
code, _ = run('no-such-store')
expect('an unknown store is refused', code == 2)

# With lineage, the worksheet lists every model version trained on the affected record,
# including one derived from it through a base model.
tmp = tempfile.mkdtemp()
try:
    snaps, boms = os.path.join(tmp, 'snapshots'), os.path.join(tmp, 'aiboms')
    os.makedirs(snaps)
    os.makedirs(boms)
    json.dump({'id': 'snap-1', 'content_sha256': 'a' * 64, 'sources': ['feed-x'], 'records': ['rec-spilled'],
               'release_approvals': [], 'vendor_terms': []}, open(os.path.join(snaps, 'snap-1.json'), 'w'))
    base = {'metadata': {'component': {'name': 'detector', 'version': '1', 'hashes': [{'alg': 'SHA-256', 'content': 'b' * 64}]}},
            'components': [{'type': 'data', 'name': 'snap-1', 'hashes': [{'alg': 'SHA-256', 'content': 'a' * 64}]}]}
    child = {'metadata': {'component': {'name': 'detector-tuned', 'version': '2', 'hashes': [{'alg': 'SHA-256', 'content': 'c' * 64}]}},
             'components': [{'type': 'machine-learning-model', 'name': 'detector', 'hashes': [{'alg': 'SHA-256', 'content': 'b' * 64}]}]}
    json.dump(base, open(os.path.join(boms, 'detector.cdx.json'), 'w'))
    json.dump(child, open(os.path.join(boms, 'detector-tuned.cdx.json'), 'w'))
    code, out = run('kestrel-ml-training', '--lineage', snaps, boms, 'rec-spilled')
    expect('lineage lists the model trained on the record', code == 0 and 'detector 1' in out)
    expect('lineage lists the model derived through its base', 'detector-tuned 2' in out)
    code, out = run('kestrel-ml-training', '--lineage', snaps, boms, 'rec-clean')
    expect('lineage lists no model for an unaffected record', code == 0 and 'Model versions reached: none recorded' in out)
finally:
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print('every spill trace case passed')
