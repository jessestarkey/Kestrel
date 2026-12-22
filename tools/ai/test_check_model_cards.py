"""Tests for check_model_cards.py and infra/pipeline/scripts/model_card.py. AI-5.8.1 and AI-5.8.2.

The committed register must pass, and each broken copy must fail with the rule it breaks.
A card is then generated from a notional run record, AI-BOM, results, and decision, and
its publication is refused until every required reviewer approves it.
Run from the repository root: python tools/ai/test_check_model_cards.py
"""
import copy, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'pipeline', 'scripts'))
import check_model_cards as c  # noqa: E402
import model_card as mc  # noqa: E402
import ai_bom  # noqa: E402

REAL = c.load_all()


def card(d, m):
    return d['reg']['cards'][m]


VERSION = {'model': 'person-detection', 'run': 'person-detection-train-0007', 'artifact': 'artifactory.kestrel.mil/ml-models/person-detection@sha256:' + 'c' * 64,
           'card_sha256': 'd' * 64, 'published': '2099-01-05', 'page': 'Model Cards/person-detection/0007',
           'reviews': [{'role': 'owner', 'reviewer': 'Data Team lead', 'decision': 'approved', 'date': '2099-01-02'},
                       {'role': 'security', 'reviewer': 'Priya Raman', 'decision': 'approved', 'date': '2099-01-03'},
                       {'role': 'privacy', 'reviewer': 'Mei Hartigan', 'decision': 'approved', 'date': '2099-01-04'}]}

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
