"""Prove check_training_data.py passes the real registers and rejects each broken copy, and
that label_audit.py, snapshot.py, and model_lineage.py behave as their registers say.
AI-2.2.1, AI-2.2.2, AI-2.4.1, and AI-2.4.2.

Dates are built from tools/clock.json. Files go under a temporary directory outside the
repository, removed at the end.
Run from the repository root: python infra/catalog/test_check_training_data.py
"""
import copy, datetime, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'pipeline', 'scripts'))
import check_training_data as ct  # noqa: E402
import label_audit as la  # noqa: E402
import model_lineage as ml  # noqa: E402
import snapshot as sn  # noqa: E402

REAL = ct.load_all()
CLOCK = REAL['clock']
failed = []


def expect(label, ok, detail=''):
    print(f"{'passed' if ok else 'FAILED'}: {label} {'' if ok else detail}")
    if not ok:
        failed.append(label)


def src(d, i):
    return d['ann']['sources'][i]


REG_CASES = {
    'a source with an unregistered feed': (lambda d: src(d, 0).update(feed='crowd-labels'), 'not in the source register'),
    'a source accepted before its feed': (lambda d: src(d, 1).update(status='active'), 'but its feed'),
    'a source in an unregistered zone': (lambda d: src(d, 0)['zones'].append('vendor-portal'), 'not a registered store'),
    'a source with no authentication': (lambda d: src(d, 2).pop('authenticated_by'), 'names no authentication'),
    'an outside labeling service not in the supplier register': (lambda d: d['ann']['external_suppliers'].append({'supplier': 'Acme Labeling'}), 'not in the supplier register'),
    'no supplier criteria': (lambda d: d['ann'].update(supplier_criteria=[]), 'criteria must be stated'),
    'a review cadence other than annual': (lambda d: d['ann']['review'].update(cadence='Periodic (Semi-Annual)'), 'each year'),
    'a review after the clock': (lambda d: d['ann']['review']['reviews'].append({'date': (CLOCK + datetime.timedelta(days=3)).isoformat(), 'by': 'Data Team lead'}), 'after the clock'),
    'a review more than a year old': (lambda d: d['ann']['review']['reviews'].append({'date': (CLOCK - datetime.timedelta(days=400)).isoformat(), 'by': 'Data Team lead'}), 'within the last year'),
    'an agreement floor above one': (lambda d: d['ann']['audit'].update(min_agreement=85), 'between 0 and 1'),
    'a modality with no schema': (lambda d: d['ann']['audit']['schema'].pop('rf'), 'label schema'),
    'a snapshot point that only flags': (lambda d: next(c for c in d['consumers']['consumers'] if c['id'] == 'training-snapshots').update(on_unverified='flag'), 'must block'),
    'snapshots named by tag': (lambda d: d['snap']['lakefs'].update(identifier='tag'), 'named by its lakeFS commit'),
    'unprotected snapshot branches': (lambda d: d['snap']['lakefs']['protected_branches'].remove('snapshots/*'), 'must be protected'),
    'no pipeline run in the commit metadata': (lambda d: d['snap']['lakefs']['commit_metadata'].remove('kestrel.pipeline-run'), 'pipeline run'),
    'a record field the script does not write': (lambda d: d['snap']['binding']['record_fields'].append('approved_by'), 'snapshot.py writes'),
    'retention against another DMP row': (lambda d: d['snap']['retention'].update(dmp_row=8), 'DMP row 7'),
    'a retirement while a model still traces to it': (lambda d: d['snap']['retention']['retired'].append({'snapshot': 'x', 'approved_by': 'ML Team lead', 'date': '2028-01-01', 'in_service_models': ['m']}), 'still traced'),
    'a training feed with no tier': (lambda d: next(f for f in d['feeds']['feeds'] if f['id'] == 'training-release').pop('training'), 'no trust tier'),
    'a training feed landing pickles': (lambda d: next(f for f in d['feeds']['feeds'] if f['id'] == 'federated-updates')['training']['formats'].append('pickle'), 'not an approved training format'),
    'an extension both approved and restricted': (lambda d: d['poison']['trust_boundary']['approved_formats']['json'].append('.pkl'), 'both approved and restricted'),
    'a tier promotion with no approver': (lambda d: d['poison']['trust_boundary']['promotion'].pop('approver'), 'name its approver'),
    'a screen floor above one': (lambda d: d['poison']['screen']['floors'].update(outlier_score=5), 'between 0 and 1'),
    'a screen with no near-duplicate floor': (lambda d: d['poison']['screen']['floors'].pop('near_duplicate_score'), 'near-duplicate'),
    'a class shift ceiling looser than the audit': (lambda d: d['poison']['screen'].update(max_class_shift=0.3), "label audit's"),
    'quarantine with no mislabeled outcome': (lambda d: d['poison']['quarantine'].update(outcomes=['cleared', 'poisoned']), 'outcomes'),
    'a retraining runbook that does not exist': (lambda d: d['poison']['quarantine']['retraining'].update(runbook='AR-99'), 'not in the response runbooks'),
    'an adjudication after the clock': (lambda d: d['poison']['quarantine']['adjudications'].append({'sample': 's', 'outcome': 'cleared', 'by': 'Data Team lead', 'date': (CLOCK + datetime.timedelta(days=5)).isoformat()}), 'after the clock'),
    'a retraining decision naming no models': (lambda d: d['poison']['quarantine']['retraining_decisions'].append({'sample': 's', 'models': [], 'decision': 'retrain', 'by': 'ML Team lead', 'date': '2028-01-01'}), 'needs its models'),
}
found = ct.check(REAL)
expect('the real registers', not found, found)
for label, (change, want) in REG_CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = ct.check(d)
    expect(f'rejects {label}', any(want in e for e in found), found[:3])

# The audit, on a clean batch and on broken copies of it.
def batch():
    items = []
    for i in range(50):
        label = 'vehicle' if i % 2 else 'vessel'
        anns = [{'label': label, 'source': 'data-team-annotators', 'by': 'annotator-a'}]
        if i < 6:
            anns.append({'label': label, 'source': 'data-team-annotators', 'by': 'annotator-b'})
        it = {'id': f'f{i}', 'annotations': anns}
        if i in (10, 11):
            it['gold'] = label
        items.append(it)
    return {'batch': 'B-1', 'modality': 'eoir', 'baseline': {'vehicle': 0.5, 'vessel': 0.5}, 'items': items}


r = la.audit(batch())
expect('a clean batch passes its audit', not r['held'], r['problems'])
AUDIT_CASES = {
    'an unregistered source': (lambda b: b['items'][0]['annotations'][0].update(source='crowd-labels'), '(1)'),
    'a source not yet active': (lambda b: b['items'][0]['annotations'][0].update(source='analyst-corrections'), '(1)'),
    'an annotation with no identity': (lambda b: b['items'][0]['annotations'][0].update(by=''), 'no authenticated identity'),
    'an IL6 correction with no release record': (lambda b: b['items'][0]['annotations'][0].update(source='il6-model-corrections'), 'release record'),
    'a label outside the schema': (lambda b: b['items'][7]['annotations'][0].update(label='tank'), '(2)'),
    'too few double-labeled items': (lambda b: [it['annotations'].__setitem__(slice(1, None), []) for it in b['items']], 'double-labeled'),
    'no gold items': (lambda b: [it.pop('gold', None) for it in b['items']], 'gold answers'),
    'annotators who disagree': (lambda b: [it['annotations'][1].update(label='aircraft') for it in b['items'][:6]], '(4)'),
    'an annotator wrong on gold items': (lambda b: [b['items'][i]['annotations'][0].update(label='structure') for i in (10, 11)], '(5)'),
    'a flipped class balance': (lambda b: [it['annotations'][0].update(label='vehicle') for it in b['items'][12:]], '(6)'),
}
for label, (change, want) in AUDIT_CASES.items():
    b = batch()
    change(b)
    r = la.audit(b)
    expect(f'holds a batch with {label}', r['held'] and any(want in p for p in r['problems']), r['problems'])
b = batch()
b['items'][7]['annotations'][0]['label'] = 'tank'
expect('names the failing item for relabeling', 'f7' in la.audit(b)['relabel'])

# Snapshots, their binding, and lineage.
OBJS = [{'path': f'eoir/f{i}.tif', 'sha256': f'{i:064x}', 'record': f'kestrel-ml-training/eoir/f{i}.tif', 'source': 'training-release',
         'release_approval': 'REL-MT1-0042', 'vendor_terms': ['Payload Vendor A, government purpose rights'],
         'privacy': 'blurring-cropping, blur by Elena Vasquez on 2099-01-02, baseline 1.0', 'screen': 'passed'} for i in range(3)]
COMMIT = 'c' * 64
rec = sn.record(OBJS, COMMIT, 'gitlab:pipeline/9911', 'runner-data')
expect('a snapshot is named by its commit', rec['id'] == f'lakefs://ml-training/{COMMIT}')
expect('an unchanged commit verifies', sn.verify(rec, OBJS) == [])
swapped = copy.deepcopy(OBJS)
swapped[1]['sha256'] = 'f' * 64
expect('a substituted object fails verification', any('content hash' in p for p in sn.verify(rec, swapped)))
expect('the content hash does not depend on listing order', sn.content_hash(OBJS) == sn.content_hash(list(reversed(OBJS))))
meta, event = sn.binding(rec)
expect('the ledger event binds the run to the content hash', event['actor'] == 'gitlab:pipeline/9911' and event['output'] == rec['content_sha256'])
for label, objs, commit in (('an object without vendor terms', [dict(OBJS[0], vendor_terms=[])], COMMIT),
                            ('an object without provenance', [dict(OBJS[0], record='')], COMMIT),
                            ('an object without a privacy technique', [dict(OBJS[0], privacy='')], COMMIT),
                            ('an object held by the poisoning screen', [dict(OBJS[0], screen='held')], COMMIT),
                            ('an unscreened object', [{k: v for k, v in OBJS[0].items() if k != 'screen'}], COMMIT),
                            ('a snapshot named by a branch', OBJS, 'main')):
    try:
        sn.record(objs, commit, 'run', 'who')
        expect(f'refuses {label}', False)
    except ValueError:
        expect(f'refuses {label}', True)

import ai_bom  # noqa: E402

tmp = tempfile.mkdtemp()
try:
    snaps, boms = os.path.join(tmp, 'snaps'), os.path.join(tmp, 'boms')
    os.makedirs(snaps)
    os.makedirs(boms)
    json.dump(rec, open(os.path.join(snaps, 's1.json'), 'w'))
    lock = 'torch==2.5.1 --hash=sha256:' + '1' * 64 + '\n'

    def make(name, weights_bytes, base):
        w = os.path.join(tmp, name + '.safetensors')
        open(w, 'wb').write(weights_bytes)
        run = {'run_id': name, 'definition_sha384': '2' * 96, 'environment_sha256': '3' * 64,
               'image': 'artifactory.kestrel.mil/ml/training-base@sha256:' + '4' * 64, 'ended': '2028-09-01T00:00:00Z',
               'model': {'name': name, 'sha256': ai_bom.sha256(w)},
               'snapshots': [{'id': rec['id'], 'content_hash': rec['content_sha256'], 'zone': 'ML training zone', 'vendor_terms': rec['vendor_terms']}],
               'base_model': base, 'hyperparameters': {'lr': 0.001}, 'approach': 'supervised', 'task': 'object-detection'}
        bom = ai_bom.generate(run, lock, w)
        json.dump(bom, open(os.path.join(boms, name + '.cdx.json'), 'w'))
        return ai_bom.sha256(w)

    scratch = make('person-detection', b'scratch weights', {'name': 'none, trained from scratch', 'sha256': None})
    child = make('onboard-detection', b'child weights', {'name': 'person-detection', 'sha256': scratch})
    lin = ml.Lineage(ml.load_dir(snaps, '.json'), ml.load_dir(boms, '.cdx.json'))
    back = lin.back(scratch)
    expect('back from a fielded model reaches its snapshot, feed, and approval',
           back and back['snapshots'] and back['snapshots'][0]['sources'] == ['training-release'] and 'REL-MT1-0042' in back['snapshots'][0]['release_approvals'])
    expect('back from a fine-tuned model goes through its base', lin.back(child).get('through_base'))
    expect('forward from the feed reaches both models, one through its base', len(lin.forward('training-release')) == 2)
    expect('forward from one record reaches both models', len(lin.forward(OBJS[0]['record'])) == 2)
    expect('forward from an unrelated source reaches nothing', lin.forward('il6-releases') == [])
    expect('retirement is refused while a model in service traces to the snapshot', sn.retire(rec['id'], boms, {scratch}) != [])
    expect('retirement is allowed once no model in service traces to it', sn.retire(rec['id'], boms, set()) == [])
    os.remove(os.path.join(snaps, 's1.json'))
    expect('a model whose snapshot has no record is reported', ml.Lineage([], ml.load_dir(boms, '.cdx.json')).back(scratch)['unrecorded'])
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print('All cases behaved as expected')
