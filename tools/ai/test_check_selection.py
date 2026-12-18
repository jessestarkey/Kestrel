"""Prove check_selection.py passes the real records and rejects each broken copy.

Each case changes one thing in a deep copy of the records, the catalog, the board, or
AISP Section 2, and must fail for its own reason. The clock is read from tools/clock.json.
Run from the repository root: python tools/ai/test_check_selection.py
"""
import copy, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_selection as cs  # noqa: E402

SEL, USES, CAT, BOARD = cs.load('selections.yaml'), cs.load('use-cases.yaml'), cs.load('catalog.yaml'), cs.load('board.yaml')
AISP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def rec(d, model):
    return next(r for r in d['sel']['records'] if r['model'] == model)


def cand(d, model, cid):
    return next(c for c in rec(d, model)['candidates'] if c['id'] == cid)


def case(change):
    d = {'sel': copy.deepcopy(SEL), 'uses': copy.deepcopy(USES), 'catalog': copy.deepcopy(CAT), 'board': copy.deepcopy(BOARD), 'aisp': AISP, 'clock': CLOCK}
    change(d)
    return d


CASES = {
    'a criterion AISP does not list': (lambda d: d['sel']['criteria'].append('Price'), 'differ from AISP Section 2'),
    'AISP drops the evidence criterion': (lambda d: d.update(aisp=AISP.replace('- **Evidence.** What', '- What')), 'differ from AISP Section 2'),
    'a model no record covers': (lambda d: rec(d, 'embedding')['covers'].remove('embedding'), 'covered by 0 selection records'),
    'a model two records cover': (lambda d: rec(d, 'detection')['covers'].append('person-detection'), 'covered by 2 selection records'),
    'a record with no alternative': (lambda d: rec(d, 'foundation').update(candidates=rec(d, 'foundation')['candidates'][:1]), 'names no alternative'),
    'a candidate that skips a criterion': (lambda d: cand(d, 'detection', 'detr-resnet50')['answers'].pop('Licensing'), 'does not answer Licensing'),
    'an ineligible candidate with no reason': (lambda d: cand(d, 'foundation', 'open-weight-llm').pop('reason'), 'with no reason'),
    'a shortlisted candidate with no license assessment': (lambda d: cand(d, 'detection', 'detr-resnet50')['risk'].pop('license'), 'license, and corpus assessment'),
    'a corpus with nothing recorded as accepted': (lambda d: cand(d, 'embedding', 'azure-openai-embedding')['risk']['corpus'].pop('accepted'), 'corpus assessment'),
    'a selection that was not shortlisted': (lambda d: rec(d, 'detection').update(selected='ultralytics-yolo'), 'not a shortlisted candidate'),
    'a selection the catalog suspended': (lambda d: next(e for e in d['catalog']['entries'] if e['id'] == 'azure-openai-chat').update(status='suspended'),
                                          'not an approved catalog entry'),
    'a covered model that does not rely on the selection': (lambda d: next(e for e in d['catalog']['entries'] if e['id'] == 'torchvision-detection-checkpoint')['used_by'].remove('person-detection'),
                                                            'does not rely on its selection'),
    'a residual risk with no owner': (lambda d: rec(d, 'foundation')['residual_risks'][0].pop('owner'), 'without an owner'),
    'a record the board did not approve': (lambda d: d['board']['selection_decisions'][0]['records'].remove('embedding@1'), 'not a board selection decision'),
    'a new version with no decision': (lambda d: rec(d, 'foundation').update(version=2), 'not a board selection decision'),
    'a decision without quorum': (lambda d: d['board']['selection_decisions'][0].update(present=['chair', 'ml-lead']), 'lacked quorum'),
    'a decision after the clock': (lambda d: d['board']['selection_decisions'][0].update(date=(CLOCK + datetime.timedelta(days=3)).isoformat()), 'after the demo clock'),
    'AISP does not link the page': (lambda d: d.update(aisp=AISP.replace('(AI-Model-Selection-Records)', '(somewhere)')), 'does not link'),
}

failed = []
found = cs.check(SEL, USES, CAT, BOARD, AISP, CLOCK)
print(f"{'passed' if not found else 'FAILED'}: the real records {found if found else ''}")
failed += ['the real records'] if found else []
for label, (change, expect) in CASES.items():
    found = cs.check(**case(change))
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
