"""Prove impact.py resolves a model or a version to the right use cases.

Run from the repository root: python tools/ai/test_impact.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from impact import affected

REG = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
fails = []


def check(name, cond):
    print(f"{'ok' if cond else 'FAILED'}: {name}")
    if not cond:
        fails.append(name)


ids = lambda rows: [r['id'] for r in rows]
named = lambda m: sorted(u['id'] for u in REG['use_cases'] if m in u['models'] and u['status'] != 'retired')
check('the foundation model reaches every use case that names it', sorted(ids(affected(REG, 'foundation'))) == named('foundation'))
check('High use cases come first', affected(REG, 'foundation')[0]['tier'] == 'High')
check('the embedding model reaches only its own use case', ids(affected(REG, 'embedding')) == named('embedding'))
reg = copy.deepcopy(REG)
uc = lambda i: next(u for u in reg['use_cases'] if u['id'] == i)
uc('AIUC-001')['runs_on']['onboard-detection'] = 'KMOD-001-v2'
check('a version reaches the use case on that version', ids(affected(reg, 'onboard-detection', 'KMOD-001-v2')) == ['AIUC-001'])
check('a version no use case runs reaches none', affected(reg, 'onboard-detection', 'KMOD-001-v1') == [])
uc('AIUC-006').update(status='retired', models=[], runs_on={})
check('a retired use case is not affected', 'AIUC-006' not in ids(affected(reg, 'foundation')))
if fails:
    sys.exit(f'{len(fails)} failed')
print('impact.py resolves models and versions to the use cases they affect')
