"""Prove check_regulatory.py passes the real mapping and rejects each broken copy.

Each case changes one thing in a deep copy of the mapping, the use case inventory, or the
charter, and must fail for its own reason. The clock is read from tools/clock.json.
Run from the repository root: python tools/ai/test_check_regulatory.py
"""
import copy, datetime, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import check_regulatory as cr  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'regulatory.yaml'), encoding='utf-8'))
USES = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
OUTCOMES = {o['id'] for o in json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))['outcomes']}
CHARTER = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md'), encoding='utf-8').read()
CLOCK = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])


def ago(days):
    return (CLOCK - datetime.timedelta(days=days)).isoformat()


def req(d, rid):
    return next(r for r in d['reg']['requirements'] if r['id'] == rid)


def uc(d, uid):
    return next(u for u in d['uses']['use_cases'] if u['id'] == uid)


CASES = {
    'an instrument with no basis': (lambda d: d['reg']['instruments'][2].pop('basis'), '(1) instrument NIST-AIRMF'),
    'an instrument the charter does not list': (lambda d: d['reg']['instruments'].append({'id': 'X', 'name': 'Some AI Act', 'basis': 'voluntary', 'authority': 'None'}),
                                                "not in the charter's Section 5 table"),
    'a requirement of no listed instrument': (lambda d: req(d, 'AICYBER-1').update(instrument='EU-AI-ACT'), '(2) AICYBER-1 names no listed instrument'),
    'a requirement with an unknown scope': (lambda d: req(d, 'AICYBER-1').update(applies_to='public'), 'known scope'),
    'a requirement with neither outcomes nor a gap': (lambda d: req(d, 'RMF-MAP-1.1').pop('satisfied_by'), 'either the outcomes'),
    'a requirement with both outcomes and a gap': (lambda d: req(d, 'RMF-MAP-1.1').update(gap='disclosure'), 'either the outcomes'),
    'a requirement naming no SADD outcome': (lambda d: req(d, 'RMF-MAP-1.1').update(satisfied_by=['AI-99.1']), 'not a SADD outcome'),
    'an unmet binding requirement with no POA&M item': (lambda d: req(d, 'RAI-EQUITABLE').update(satisfied_by=[], gap='disparate-performance'), 'no POA&M item'),
    'a duplicated requirement': (lambda d: d['reg']['requirements'].append(copy.deepcopy(req(d, 'AICYBER-1'))), 'appears more than once'),
    'an unused gap': (lambda d: req(d, 'RMF-MAP-3.5').update(gap=None, satisfied_by=['AI-6.6']), '(3) gap human-oversight is unused'),
    'a gap not re-recorded this year': (lambda d: d['reg']['gaps'][0].update(recorded=ago(400)), 'within the last year'),
    'a gap owner the charter does not name': (lambda d: d['reg']['gaps'][2].update(owner='Data Team lead'), "charter's gap table does not name"),
    'a mapping not run this year': (lambda d: d['reg']['mapping'].update(run=ago(400)), '(5) the mapping has not been run'),
    'a use case that becomes agentic': (lambda d: uc(d, 'AIUC-004')['criteria'].update(acts='proposes'), "AIUC-004's scope has changed"),
    'a use case that takes in personal data': (lambda d: uc(d, 'AIUC-002')['criteria']['data'].append('personal'), "AIUC-002's scope has changed"),
    'a new use case the mapping never saw': (lambda d: d['uses']['use_cases'].append(dict(copy.deepcopy(uc(d, 'AIUC-006')), id='AIUC-008')), "AIUC-008's scope has changed"),
    'a watch with no named holder': (lambda d: d['reg']['watch'].pop('holder'), '(6) the watch names no position'),
    'a watch apart from the general one': (lambda d: d['reg']['watch'].update(combined_with=None), '(6) the watch names no position'),
    'a watch that has not sat this quarter': (lambda d: d['reg']['watch']['log'][-1].update(date=ago(120)), 'within the last quarter'),
    'a sitting with no findings': (lambda d: d['reg']['watch']['log'][-1].pop('found'), 'records no sources checked or findings'),
}

failed = []
found = cr.check(REG, USES, OUTCOMES, CHARTER, CLOCK)
print(f"{'passed' if not found else 'FAILED'}: the real mapping {found if found else ''}")
failed += ['the real mapping'] if found else []
for label, (change, expect) in CASES.items():
    d = {'reg': copy.deepcopy(REG), 'uses': copy.deepcopy(USES), 'outcomes': OUTCOMES, 'charter': CHARTER, 'clock': CLOCK}
    change(d)
    found = cr.check(**d)
    ok = any(expect in e for e in found)
    print(f"{'rejected' if ok else 'ACCEPTED'}: {label}{'' if ok else ' ' + str(found[:3])}")
    failed += [] if ok else [label]
fwd = {(o, r['id']) for r in REG['requirements'] for o in r.get('satisfied_by') or []}
rev = {(o, rid) for o, ids in cr.reverse(REG).items() for rid in ids}
ok = fwd == rev
print(f"{'passed' if ok else 'FAILED'}: the reverse index holds exactly the forward trace")
failed += [] if ok else ['the reverse index']
if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 2} cases behaved as expected')
