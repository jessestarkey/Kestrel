"""Prove check_regulatory.py passes the real register and rejects each broken copy.

Each case changes one thing in a deep copy of the register or its sources, and must fail
for its own reason. Entries are found by ID, never by a placeholder value, and dates are
built from tools/clock.json.
Run from the repository root: python tools/compliance/test_check_regulatory.py
"""
import copy, datetime, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_regulatory as cr  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'regulatory.yaml'), encoding='utf-8'))
SRC = cr.load_sources()
CLOCK = SRC['clock']


def ago(days):
    return (CLOCK - datetime.timedelta(days=days)).isoformat()


def req(d, rid):
    return next(r for r in d['reg']['requirements'] if r['id'] == rid)


def inst(d, iid):
    return next(i for i in d['reg']['instruments'] if i['id'] == iid)


def gapped(d):
    """Give WF-2 an owned gap again, as it held before GV-2.3 took it, and return the gap."""
    r = req(d, 'WF-2')
    r.pop('satisfied_by', None)
    r.pop('controls', None)
    r['gap'] = 'workforce-coding'
    g = {'id': 'workforce-coding', 'title': 'Cyber workforce position coding and qualification tracking', 'owner': 'ISSM',
         'route': 'Security Awareness and Training Program takes it at its next annual review',
         'owning_outcome': 'GV-2.3', 'target': (CLOCK + datetime.timedelta(days=90)).isoformat(), 'recorded': ago(30)}
    d['reg'].setdefault('gaps', []).append(g)
    return g


CASES = {
    'an instrument with no basis': (lambda d: inst(d, 'DODI-8510.01').pop('basis'), '(1) DODI-8510.01 lacks'),
    'an instrument with an unknown basis': (lambda d: inst(d, 'DFARS-7012').update(basis='advisory'), '(1) DFARS-7012 lacks'),
    'an instrument triggered by no listed holding': (lambda d: inst(d, 'DODI-5200.48').update(triggered_by=['secret']), 'not a listed holding'),
    'a holding that triggers nothing': (lambda d: d['reg']['holdings'].append({'id': 'biometrics', 'text': 'Biometric records'}), 'holding biometrics triggers no instrument'),
    'an instrument the plan does not list': (lambda d: inst(d, 'DODI-8530.01').update(name='DoDI 8530.02'), "Section 1's table"),
    'an AI instrument the AI slice lacks': (lambda d: inst(d, 'DOD-AICYBER').update(id='DOD-AIX'), 'AI slice, which does not list it'),
    'an instrument never decomposed': (lambda d: d['reg']['requirements'].__setitem__(slice(None), [r for r in d['reg']['requirements'] if r['instrument'] != 'DODI-5400.16']),
                                       'never broken into requirements'),
    'a requirement of no listed instrument': (lambda d: req(d, 'LOG-1').update(instrument='FISMA'), '(2) LOG-1 names no listed instrument'),
    'a requirement with nothing behind it': (lambda d: req(d, 'LOG-2').pop('satisfied_by'), '(2) LOG-2 must name'),
    'a requirement with both outcomes and a gap': (lambda d: req(d, 'LOG-2').update(gap='workforce-coding'), '(2) LOG-2 must name'),
    'a requirement naming no SADD outcome': (lambda d: req(d, 'LOG-3').update(satisfied_by=['DE-9.9']), 'not a SADD outcome'),
    'a requirement citing a control outside the SCTM': (lambda d: req(d, 'LOG-3').update(controls=['AU-99']), 'not in the SCTM'),
    'a requirement inherited from no known provider': (lambda d: req(d, 'IO-2').update(inherited='nsa'), 'provider register lacks'),
    'a requirement carrying a closed POA&M item': (lambda d: req(d, 'CUI-2').update(poam='POAM-2028-003'), 'not an open POA&M item'),
    'a duplicated requirement': (lambda d: d['reg']['requirements'].append(copy.deepcopy(req(d, 'RMF-1'))), 'appears more than once'),
    'an unused gap': (lambda d: gapped(d) and req(d, 'WF-2').update(gap=None, satisfied_by=['GV-2.3']), '(3) gap workforce-coding is unused'),
    'a gap with no route': (lambda d: gapped(d).pop('route'), '(3) gap workforce-coding is unused, or lacks'),
    'a gap with no outcome or POA&M item': (lambda d: gapped(d).update(owning_outcome='GV-9.9'), 'neither an outcome'),
    'a gap past its target': (lambda d: gapped(d).update(target=ago(1)), 'passed its target date'),
    'a watch with no holder': (lambda d: d['reg']['watch'].pop('holder'), '(4) the watch names no position'),
    'a watch apart from the AI watch': (lambda d: d['reg']['watch'].update(combined_with=None), '(4) the watch names no position'),
    'an AI watch held by someone else': (lambda d: d['src']['ai']['watch'].update(holder='Ruth Castellanos'), '(4) the watch names no position'),
    'nobody reporting contract changes': (lambda d: d['reg']['watch'].pop('contract_notice'), 'contract modifications'),
    'a watch that has not sat this quarter': (lambda d: [e.update(date=ago(120)) for e in d['reg']['watch']['log']], 'within the last quarter'),
    'a sitting that skipped the contract file': (lambda d: d['reg']['watch']['log'][-1]['checked'].remove('The performer\'s contract file and every modification to it'), 'skipped'),
    'a mapping not run this year': (lambda d: d['reg']['mapping'].update(run=ago(400)), '(4) the mapping has not been run'),
}

failed = []
found = cr.check(REG, SRC)
if found:
    failed.append(f'the real register should pass, but: {found}')
d = {'reg': copy.deepcopy(REG), 'src': copy.deepcopy(SRC)}
gapped(d)
if cr.check(d['reg'], d['src']):
    failed.append(f"a sound owned gap should pass, but: {cr.check(d['reg'], d['src'])}")
for name, (mutate, expect) in CASES.items():
    d = {'reg': copy.deepcopy(REG), 'src': copy.deepcopy(SRC)}
    mutate(d)
    errs = cr.check(d['reg'], d['src'])
    if not any(expect in e for e in errs):
        failed.append(f'{name}: expected {expect!r}, got {errs}')
if failed:
    sys.exit('test_check_regulatory failed:\n  ' + '\n  '.join(failed))
print(f'test_check_regulatory: the real register passes, and all {len(CASES)} broken copies fail for their own reason')
