"""Tests for check_model_cards.py and infra/pipeline/scripts/model_card.py. AI-5.8.1 and AI-5.8.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
A card is then generated from a notional run record, AI-BOM, results, and decision, and
its publication is refused until every required reviewer approves it.
Run from the repository root: python tools/ai/test_check_model_cards.py
"""
import copy, datetime as dt, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_model_cards as c  # noqa: E402
import model_card as mc  # noqa: E402
import ai_bom  # noqa: E402
import card_review as cr  # noqa: E402

REAL = c.load_all()


def card(d, m):
    return d['reg']['cards'][m]


VERSION = {'model': 'person-detection', 'run': 'person-detection-train-0007', 'artifact': 'artifactory.kestrel.mil/ml-models/person-detection@sha256:' + 'c' * 64,
           'card_sha256': 'd' * 64, 'published': '2099-01-05', 'page': 'Model Cards/person-detection/0007',
           'reviews': [{'role': 'owner', 'reviewer': 'Data Team lead', 'decision': 'approved', 'date': '2099-01-02'},
                       {'role': 'security', 'reviewer': 'Priya Raman', 'decision': 'approved', 'date': '2099-01-03'},
                       {'role': 'privacy', 'reviewer': 'Mei Hartigan', 'decision': 'approved', 'date': '2099-01-04'}]}

# AI-6.2.2. The PMO ISSE's acceptance of VERSION's card, and the inventory entry it reaches.
ACCEPT = {'decision': 'accepted', 'by': 'Jordan Ellery', 'date': '2099-01-06', 'card_sha256': 'd' * 64, 'conditions': []}
REGISTERED = {'artifact': VERSION['artifact'], 'card_sha256': 'd' * 64, 'conditions': [], 'environments': ['cloud']}

CASES = {
    'a model with no card': (lambda d: d['reg']['cards'].pop('cloud-detection'), 'no model card entry'),
    'the wrong Assets record': (lambda d: card(d, 'onboard-detection').update(assets='KMOD-009'), 'Assets record'),
    'no unfit uses': (lambda d: card(d, 'cloud-detection').update(out_of_scope=[]), 'unfit for'),
    'no failure modes': (lambda d: card(d, 'person-detection').update(failure_modes=[]), 'at least one known failure mode'),
    'a vague failure mode': (lambda d: card(d, 'person-detection')['failure_modes'][0].update(tested_by=[]), 'names the suite attacks'),
    'a failure mode tested by nothing real': (lambda d: card(d, 'cloud-detection')['failure_modes'][0].update(tested_by=['OOD-MOON']), 'names the suite attacks'),
    'an envelope with an unapproved dataset': (lambda d: card(d, 'person-detection')['envelope'].update(data_sources=['payload-vendor-reference']), 'not an approved catalog dataset'),
    'an envelope with no hyperparameter baseline': (lambda d: card(d, 'onboard-detection')['envelope'].update(hyperparameters='As tuned'), 'hyperparameter baseline'),
    'no privacy reviewer': (lambda d: d['reg']['reviewers'].pop('privacy'), 'privacy officer'),
    'a card kept out of the offline package': (lambda d: d['integrity']['offline_packages'].update(required_members=['weights']), 'model-card member'),
    'a published card the privacy officer never saw': (lambda d: d['reg'].update(versions=[dict(VERSION, reviews=VERSION['reviews'][:2])]), 'published without approval'),
    'a published card a reviewer returned': (lambda d: d['reg'].update(versions=[dict(VERSION, reviews=VERSION['reviews'][:1] + [dict(VERSION['reviews'][1], decision='returned')] + VERSION['reviews'][2:])]), 'published without approval'),
    'a version with no card digest': (lambda d: d['reg'].update(versions=[dict(VERSION, card_sha256='x')]), 'card digest'),
    'a certification review with no backup reviewer': (lambda d: d['reg']['certification_review'].update(reviewers=['Jordan Ellery']), '(7)'),
    'a review that drops the out-of-scope section': (lambda d: d['reg']['certification_review']['required_sections'].remove('reviewed.out_of_scope'), 'reviewed.out_of_scope'),
    'a card accepted by someone else': (lambda d: d['reg'].update(versions=[dict(VERSION, certification=dict(ACCEPT, by='Owen Pritchard'))]), 'certification reviewer'),
    'a rejection with no reasons': (lambda d: d['reg'].update(versions=[dict(VERSION, certification=dict(ACCEPT, decision='rejected'))]), 'states its reasons'),
    'an accepted card that is not the one the version carries': (lambda d: d['reg'].update(versions=[dict(VERSION, certification=dict(ACCEPT, card_sha256='e' * 64))]), 'by digest'),
    'an inventory entry missing a condition': (lambda d: (d['reg'].update(versions=[dict(VERSION, certification=dict(ACCEPT, conditions=['Advisory use only until OOD-SEASON passes']))]),
                                                          d['records']['person-detection'].update(versions=[dict(REGISTERED)])), 'every condition'),
    'an accepted card that never reached its environment': (lambda d: (d['reg'].update(versions=[dict(VERSION, certification=dict(ACCEPT, date=d['clock'] - dt.timedelta(days=30)))]),
                                                                       d['records']['person-detection'].update(versions=[dict(REGISTERED)])), 'has not reached cloud'),
    'an AISP that drops the generator': (lambda d: d.update(aisp=d['aisp'].replace('infra/pipeline/scripts/model_card.py', 'x')), 'model_card.py'),
}


def script_cases():
    fails = []
    tmp = tempfile.mkdtemp()
    try:
        weights = os.path.join(tmp, 'model.safetensors')
        open(weights, 'wb').write(b'notional weights')
        run = {'run_id': 'person-detection-train-0007', 'experiment': 'person-detection', 'code_revision': 'e' * 40,
               'definition_sha384': '6' * 96, 'environment_sha256': '7' * 64, 'image': 'artifactory.kestrel.mil/ml/train@sha256:' + '8' * 64,
               'ended': '2099-01-01T00:00:00Z', 'model': {'name': 'person-detection', 'version': '0.7.0', 'sha256': ai_bom.sha256(weights)},
               'snapshots': [{'id': 'lakefs://ml-training/people@abc', 'content_hash': '4' * 64, 'zone': 'ML training zone', 'vendor_terms': ['KESTREL collection, no vendor terms']}],
               'base_model': {'name': 'torchvision-detection-checkpoint', 'sha256': '5' * 64, 'registry_path': 'ml-models/torchvision'},
               'hyperparameters': {'lr': 0.001}, 'approach': 'supervised', 'task': 'object detection', 'metrics': {'map': 0.71}}
        bom = ai_bom.generate(run, 'torch==2.5.1\n', weights)
        results = {'model': 'person-detection', 'results': {
            'evasion': {'attacks': [{'id': 'EV-WB-PGD', 'cases': 1500, 'success_rate': 0.03}]},
            'ood': {'abstained': True, 'conditions': [{'id': 'OOD-WEATHER', 'cases': 300, 'detected': 291, 'confident_wrong': 2},
                                                      {'id': 'OOD-SENSOR', 'cases': 300, 'detected': 297, 'confident_wrong': 0}]}}}
        decision = {'decision': 'fail', 'level': 4, 'notes': ['OOD-WEATHER: 2 confident wrong answers in 300'],
                    'shortfalls': [{'class': 'evasion', 'item': 'EV-PATCH', 'why': 'not run'}]}
        art = 'artifactory.kestrel.mil/ml-models/person-detection@sha256:' + 'c' * 64
        k = mc.card('person-detection', run, bom, results, decision, art, REAL['reg'], REAL['robustness'])
        g = k['generated']
        if [t['id'] for t in g['tested_conditions']] != ['OOD-WEATHER', 'OOD-SENSOR']:
            fails.append('generate: the tested conditions come from the results')
        if not any('OOD-WEATHER' in x for x in g['limits']) or any('OOD-SENSOR' in x for x in g['limits']):
            fails.append('generate: a condition below its target becomes a limit, and one at target does not')
        if not any('EV-PATCH' in x for x in g['failure_modes']):
            fails.append('generate: a shortfall becomes a failure mode found in testing')
        if k['reviewed']['intended_use'] != REAL['reg']['cards']['person-detection']['intended_use'] or k['assets'] != 'KMOD-003':
            fails.append('generate: the reviewed half comes from the register, apart from the generated half')
        md = mc.markdown(k)
        if md.index('## Reviewed statements') > md.index('## Generated from pipeline evidence') or 'snapshots lakefs://ml-training/people@abc' not in md:
            fails.append('markdown: the reviewed and generated halves have their own headings, and lineage is named')
        sha = mc.digest(k)
        reg = copy.deepcopy(REAL['reg'])
        if not mc.ready(k, reg):
            fails.append('ready: a card the register does not record is refused')
        reg['versions'] = [dict(VERSION, card_sha256=sha, reviews=VERSION['reviews'][:2])]
        if not any('privacy reviewer' in e for e in mc.ready(k, reg)):
            fails.append('ready: the privacy officer must approve a person-detection card')
        reg['versions'] = [dict(VERSION, card_sha256=sha)]
        if mc.ready(k, reg):
            fails.append(f'ready: a card every reviewer approved is refused: {mc.ready(k, reg)}')
    finally:
        shutil.rmtree(tmp)
    return fails


def review_cases(run, bom, results, decision, art, sha):
    """AI-6.2.1 and AI-6.2.2: card_review.py's review and its certification gate."""
    fails, reg = [], REAL['reg']
    full = copy.deepcopy(results)
    full['run'] = run['run_id']
    full['results']['evasion']['attacks'].append({'id': 'EV-PATCH', 'cases': 1500, 'success_rate': 0.01})
    full['results']['ood']['conditions'].append({'id': 'OOD-SEASON', 'cases': 300, 'detected': 296, 'confident_wrong': 0})
    clean = {'decision': 'pass', 'level': 4, 'notes': [], 'shortfalls': []}
    k = mc.card('person-detection', run, bom, full, clean, art, reg, REAL['robustness'])
    if cr.review(k, full, clean, art, reg):
        fails.append(f'review: a faithful card is faulted: {cr.review(k, full, clean, art, reg)}')
    if not any(f.startswith('(1)') for f in cr.review(k, full, clean, art.replace('c' * 64, 'f' * 64), reg)):
        fails.append('review: a card carried forward from another artifact is returned')
    worse = dict(clean, shortfalls=[{'class': 'ood', 'item': 'OOD-SEASON', 'why': 'detection rate below the minimum'}])
    if not any(f.startswith('(3)') for f in cr.review(k, full, worse, art, reg)):
        fails.append('review: a shortfall the card does not disclose is returned')
    if not any(f.startswith('(4)') for f in cr.review(k, dict(results, run=run['run_id']), clean, art, reg)):
        fails.append('review: a failure mode tested by a suite this candidate never ran is returned')
    bare = copy.deepcopy(k)
    bare['reviewed']['out_of_scope'] = []
    if not any(f.startswith('(2)') for f in cr.review(bare, full, clean, art, reg)):
        fails.append('review: a card missing a required section is returned')
    r2 = copy.deepcopy(reg)
    if not cr.certifiable(r2, 'person-detection', run['run_id'], sha)[1]:
        fails.append('certifiable: a version with no card record is blocked')
    r2['versions'] = [dict(VERSION, run=run['run_id'], card_sha256=sha, certification=dict(ACCEPT, card_sha256=sha, conditions=['Advisory only']))]
    conds, probs = cr.certifiable(r2, 'person-detection', run['run_id'], sha)
    if probs or conds != ['Advisory only']:
        fails.append(f'certifiable: an accepted card passes with its conditions: {probs}')
    if not cr.certifiable(r2, 'person-detection', run['run_id'], 'a' * 64)[1]:
        fails.append('certifiable: a card edited after acceptance is blocked')
    r2['versions'][0]['certification']['decision'] = 'rejected'
    if not cr.certifiable(r2, 'person-detection', run['run_id'], sha)[1]:
        fails.append('certifiable: a rejected card blocks the version')
    return fails


def main():
    fails = []
    base = c.check(REAL)
    if base:
        fails.append('the committed register fails: ' + '; '.join(base))
    for name, (edit, expect) in CASES.items():
        d = {k: (v if k == 'gate' else copy.deepcopy(v)) for k, v in REAL.items()}
        edit(d)
        errs = c.check(d)
        if not any(expect in e for e in errs):
            fails.append(f'{name}: expected {expect!r}, got {errs}')
    fails += script_cases()
    if fails:
        sys.exit('\n'.join(fails))
    print(f'model cards: the register passes, {len(CASES)} broken copies fail, and the generator and publication gate behave')


if __name__ == '__main__':
    main()
