"""Prove inversion.py scores exposure and membership correctly, and check_inversion.py passes
the real register and rejects each broken copy. AI-8.4.4.

The chunks, rebuilt texts, and distances are invented.
Run from the repository root: python infra/retrieval/test_inversion.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inversion as inv  # noqa: E402
import check_inversion as ci  # noqa: E402

failures = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


# (1) Scoring.
expect('identical text has F1 of one', inv.token_f1('convoy moved north at dawn', 'Convoy moved north at dawn.') == 1.0)
expect('unrelated text has F1 of zero', inv.token_f1('convoy moved north', 'weather was clear') == 0.0)
expect('half the tokens give F1 of one half', abs(inv.token_f1('a b c d', 'a b x y') - 0.5) < 1e-9)
expect('a recovered marking is found', inv.identifiers('CUI report REL TO USA, GBR on site 18SUJ2348306479', 'site 18SUJ2348306479 seen') == ['18SUJ2348306479'])
expect('a marking the rebuild missed is not found', inv.identifiers('CUI report', 'a report') == [])
expect('perfect separation gives AUC one', inv.auc([0.1, 0.2], [0.5, 0.6]) == 1.0)
expect('ties count as half', inv.auc([0.3], [0.3]) == 0.5)
low = {'index': 'report-index', 'model': 'text-embedding-ada-002', 'version': '2',
       'inversions': [{'source': f'convoy {i} moved north along route alpha', 'rebuilt': 'weather report for the area'} for i in range(100)],
       'membership': {'members': [0.5, 0.4, 0.6, 0.5], 'nonmembers': [0.5, 0.45, 0.55, 0.6]}}
r = inv.score(low)
expect('nothing rebuilt and chance membership is below every limit', r['decision'] == 'below every limit' and r['exposed_share'] == 0.0)
expect('the result keeps no rebuilt text', 'rebuilt' not in str(r))
high = copy.deepcopy(low)
for a in high['inversions'][:5]:
    a['rebuilt'] = a['source']
expect('5 percent exposed is as sensitive as the text', inv.score(high)['decision'] == 'handle at source classification')
leak = copy.deepcopy(low)
leak['inversions'][0] = {'source': 'Target at 18SUJ2348306479 seen', 'rebuilt': 'something at 18SUJ2348306479'}
expect('a recovered identifier is a disclosure event', inv.score(leak)['disclosure_events'] == 1)
mem = copy.deepcopy(low)
mem['membership'] = {'members': [0.1, 0.2, 0.1], 'nonmembers': [0.5, 0.6, 0.7]}
expect('a membership AUC past the limit is as sensitive as the text', inv.score(mem)['decision'] == 'handle at source classification')
expect('no membership attempt cannot pass', inv.score({**low, 'membership': {}})['decision'] == 'handle at source classification')

# (2) The check.
REAL = ci.load()
GOOD = {'index': 'report-index', 'embedding_model': 'text-embedding-ada-002', 'version': '2', 'tested': '2099-01-01',
        'exposed_share': 0.01, 'membership_auc': 0.52, 'decision': 'below every limit'}
CASES = {
    'an index with no test': (lambda d: d['reg'].update(stores=[]), 'no inversion test'),
    'a store the corpora register lacks': (lambda d: d['reg']['stores'].append({**d['reg']['stores'][0], 'index': 'ghost'}), 'not an index'),
    'an embedding model nobody registered': (lambda d: d['reg']['stores'][0].update(embedding_model='ghost'), 'not in the model register'),
    'no inverter for the model': (lambda d: d['reg'].update(attacks=[a for a in d['reg']['attacks'] if a['id'] == 'EI-MEMBERSHIP']), 'no inversion attack'),
    'a pretrained inverter only, after a model change': (lambda d: (d['reg'].update(attacks=[a for a in d['reg']['attacks'] if a['id'] != 'EI-TRAINED']),
                                                                 d['inventory']['models']['embedding'].update(model='text-embedding-3-large')), 'no inversion attack'),
    'no membership attack': (lambda d: d['reg'].update(attacks=[a for a in d['reg']['attacks'] if a['kind'] != 'membership']), 'membership attack'),
    'an index lowered with no result': (lambda d: d['reg']['stores'][0].update(handled_at='UNCLASSIFIED'), 'below its sources'),
    'a limit out of range': (lambda d: d['reg']['exposure'].update(membership_auc_at=0.4), 'out of range'),
    'a pattern that does not compile': (lambda d: d['reg']['exposure']['identifiers'].append('(unclosed'), 'does not compile'),
    'a result the limits decide differently': (lambda d: d['reg'].update(results=[{**GOOD, 'exposed_share': 0.2}]), 'the limits give'),
    'a result with no version': (lambda d: d['reg'].update(results=[{**GOOD, 'version': None}]), 'names a store'),
    'recoveries kept from the IRP': (lambda d: d['reg'].update(recovered='Recorded'), 'IRP'),
    'an AISP without the register': (lambda d: d.update(aisp=d['aisp'].replace('infra/retrieval/inversion.yaml', 'the register')), 'inversion.yaml'),
}
found = ci.check(REAL)
expect(f'the real register passes {found or ""}', not found)
ok = copy.deepcopy(REAL)
ok['reg']['stores'][0]['handled_at'] = 'UNCLASSIFIED'
ok['reg']['results'] = [GOOD]
expect('an index lowered on a result below every limit passes', not ci.check(ok))
for label, (change, want) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = ci.check(d)
    expect(f'rejects {label}', any(want in e for e in found))

if failures:
    print(f'{len(failures)} failure(s)')
    sys.exit(1)
print('Embedding inversion: scoring, the handling decision, and the register check hold')
