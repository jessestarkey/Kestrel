"""Prove poison_screen.py passes a clean corpus, flags each poisoning signature, holds the
snapshot until adjudication, and traces a confirmed sample to its models. AI-2.1.2 and
AI-2.1.3.

The corpus is built in memory. The backtrace writes under a temporary directory outside
the repository, removed at the end.
Run from the repository root: python infra/catalog/test_poison_screen.py
"""
import json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pipeline', 'scripts'))
import poison_screen as ps  # noqa: E402
import snapshot as sn  # noqa: E402

failed = []


def expect(label, ok, detail=''):
    print(f"{'passed' if ok else 'FAILED'}: {label} {'' if ok else detail}")
    if not ok:
        failed.append(label)


def corpus():
    samples = []
    for i in range(40):
        samples.append({'id': f'kestrel-ml-training/tiers/program/eoir/f{i}.tif', 'sha256': f'{i:064x}',
                        'label': 'vehicle' if i % 2 else 'vessel', 'submitted_by': f'annotator-{i % 5}', 'new': i >= 20})
    return {'id': 'CORPUS-1', 'baseline': {'vehicle': 0.5, 'vessel': 0.5}, 'samples': samples}


def issues(c):
    return [{'label_score': 0.9, 'outlier_score': 0.8, 'near_duplicate_score': 0.9, 'is_near_duplicate_issue': False,
             'near_duplicate_sets': []} for _ in c['samples']]


GX = {'success': True}
c = corpus()
r = ps.decide(c, issues(c), GX)
expect('a clean corpus passes', r['status'] == 'passed' and not r['flagged'], r)


def flood(c, i):
    for s in c['samples'][20:]:
        s['submitted_by'] = 'analyst-7'


def seeded(c, i):
    for j in (3, 4):
        i[j].update(is_near_duplicate_issue=True, near_duplicate_sets=[3, 4], near_duplicate_score=0.5)


CASES = {
    'a sample far outside the expected profile': (lambda c, i: i[7].update(outlier_score=0.01), 'f7.tif', 'outlier_score'),
    'a sample whose label disagrees with its neighbors': (lambda c, i: i[8].update(label_score=0.02), 'f8.tif', 'label_score'),
    'a near-duplicate pair from two submitters': (seeded, 'f3.tif', 'near-duplicate cluster'),
    'an exact copy under another record': (lambda c, i: c['samples'][9].update(sha256=c['samples'][10]['sha256']), 'f9.tif', 'exact copy'),
    'a class whose share moved': (lambda c, i: [s.update(label='vehicle') for s in c['samples'][20:]], 'f20.tif', 'moved from'),
    'a correction flood from one account': (flood, 'f21.tif', 'analyst-7 submitted'),
}
for label, (change, sample, want) in CASES.items():
    c = corpus()
    i = issues(c)
    change(c, i)
    r = ps.decide(c, i, GX)
    got = next((f['reasons'] for f in r['flagged'] if f['id'].endswith('/' + sample)), [])
    expect(f'flags {label}', r['status'] == 'held' and any(want in x for x in got), r['flagged'][:2])
c = corpus()
expect('a failed expectation suite holds the whole corpus', ps.decide(c, issues(c), {'success': False})['status'] == 'held')
expect('a screen that missed samples holds the corpus', ps.decide(c, issues(c)[:-1], GX)['status'] == 'held')

# Holding and adjudication, then the snapshot.
c = corpus()
i = issues(c)
i[7]['outlier_score'] = 0.01
result = ps.decide(c, i, GX)
listing = [{'path': s['id'].split('/', 1)[1], 'sha256': s['sha256'], 'record': s['id'], 'source': 'training-release',
            'vendor_terms': ['Payload Vendor A'], 'privacy': 'none, baseline 1.0'} for s in c['samples']]
marked = ps.mark(listing, result, [])
expect('a flagged sample is held until adjudicated', [o['screen'] for o in marked].count('held') == 1)
try:
    sn.record(marked, 'c' * 64, 'run', 'who')
    expect('the snapshot is refused while a sample is held', False)
except ValueError as e:
    expect('the snapshot is refused while a sample is held', 'poisoning screen' in str(e))
flagged = result['flagged'][0]['id']
cleared = ps.mark(listing, result, [{'corpus': 'CORPUS-1', 'sample': flagged, 'outcome': 'cleared'}])
expect('a sample adjudicated clean returns to the corpus', len(cleared) == 40 and sn.record(cleared, 'c' * 64, 'run', 'who'))
dropped = ps.mark(listing, result, [{'corpus': 'CORPUS-1', 'sample': flagged, 'outcome': 'poisoned'}])
expect('a sample adjudicated poisoned stays out', len(dropped) == 39 and all(o['record'] != flagged for o in dropped))
whole = ps.mark(listing, ps.decide(c, i, {'success': False}), [])
expect('a corpus held whole marks every object held', all(o['screen'] == 'held' for o in whole))

# The backtrace, from a confirmed sample to the models that learned from it.
import ai_bom  # noqa: E402

tmp = tempfile.mkdtemp()
try:
    snaps, boms = os.path.join(tmp, 'snaps'), os.path.join(tmp, 'boms')
    os.makedirs(snaps)
    os.makedirs(boms)
    rec = sn.record(cleared, 'c' * 64, 'run', 'who')
    json.dump(rec, open(os.path.join(snaps, 's.json'), 'w'))
    w = os.path.join(tmp, 'm.safetensors')
    open(w, 'wb').write(b'weights')
    run = {'run_id': 'r', 'definition_sha384': '2' * 96, 'environment_sha256': '3' * 64,
           'image': 'artifactory.kestrel.mil/ml/training-base@sha256:' + '4' * 64, 'ended': '2099-01-01T00:00:00Z',
           'model': {'name': 'cloud-detection', 'sha256': ai_bom.sha256(w)},
           'snapshots': [{'id': rec['id'], 'content_hash': rec['content_sha256'], 'zone': 'ML training zone', 'vendor_terms': rec['vendor_terms']}],
           'base_model': {'name': 'none, trained from scratch', 'sha256': None}, 'hyperparameters': {'lr': 0.001},
           'approach': 'supervised', 'task': 'object-detection'}
    json.dump(ai_bom.generate(run, 'torch==2.5.1 --hash=sha256:' + '1' * 64 + '\n', w), open(os.path.join(boms, 'm.cdx.json'), 'w'))
    found = ps.backtrace(snaps, boms, [flagged, 'kestrel-ml-training/tiers/program/eoir/unknown.tif'])
    expect('the backtrace finds the model that learned from the sample', any('cloud-detection' in m for m in found[flagged]), found)
    expect('the backtrace finds nothing for a sample no snapshot holds', found['kestrel-ml-training/tiers/program/eoir/unknown.tif'] == [])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} poisoning screen cases failed')
print('every poisoning signature was flagged, held, and traced')
