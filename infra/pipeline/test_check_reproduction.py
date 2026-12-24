"""Prove check_reproduction.py passes the real register and rejects each broken copy. AI-3.2.2.

Run from the repository root: python infra/pipeline/test_check_reproduction.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_reproduction as cr  # noqa: E402

REAL = cr.load()


def aisp(old, new):
    def f(d):
        assert old in d['aisp'], old
        d['aisp'] = d['aisp'].replace(old, new)
    return f


CASES = {
    'a field the record does not hold': (lambda d: d['reg']['from_record'].append('notes'), 'not a run record field'),
    'a reproduction built from the metrics': (lambda d: d['reg']['from_record'].append('metrics'), 'produced by the run'),
    'promotion-bound runs only sampled': (lambda d: d['reg']['sample'].update(promotion_bound='sampled'), 'promotion-bound'),
    'a sample share above one': (lambda d: d['reg']['sample'].update(other_signed_rate=1.5), 'between 0 and 1'),
    'a predictable draw': (lambda d: d['reg']['sample'].update(key='The run number'), 'Key Vault'),
    'no deterministic workspace': (lambda d: d['reg']['environment'].pop('CUBLAS_WORKSPACE_CONFIG'), 'cuBLAS'),
    'a loose tolerance': (lambda d: d['reg']['tolerance']['metrics'].update(map50=0.1), 'tolerance map50'),
    'weights judged bit for bit': (lambda d: d['reg'].update(weights_digest='required'), 'weights digest'),
    'a divergence with no owner': (lambda d: d['reg']['on_divergence'].pop('finding_to'), 'opens a finding'),
    'a divergence that holds nothing': (lambda d: d['reg']['on_divergence'].update(holds='nothing'), 'opens a finding'),
    'a diverged result with no findings': (lambda d: d['reg'].update(results=[{'original': 'r1', 'reproduction': 'r2', 'outcome': 'diverged'}]), 'no findings'),
    'a result with no outcome': (lambda d: d['reg'].update(results=[{'original': 'r1', 'reproduction': 'r2'}]), 'names both runs'),
    'an AISP with another share': (aisp('a 10% sample', 'a 5% sample'), '10%'),
    'an AISP that accepts variance': (aisp('never acceptable variance', 'acceptable variance'), 'never acceptable variance'),
}

failed = []
found = cr.check(REAL)
print(f"{'passed' if not found else 'FAILED'}: the real register {found if found else ''}")
failed += ['the real register'] if found else []
for label, (change, expect) in CASES.items():
    d = copy.deepcopy(REAL)
    change(d)
    found = cr.check(d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 1} cases behaved as expected')
