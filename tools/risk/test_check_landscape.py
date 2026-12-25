"""Prove check_landscape.py rejects broken landscape records, and that threat_brief.py
drafts the charter's sections. RK-2.2.1 to RK-2.2.3.

Each case copies the landscape, the register, and the coverage statement in memory, breaks
one thing, and expects the check to name the rule. Entries are found by ID. Nothing is
written to the repository, and no case depends on the demo clock.
Run from the repository root: python tools/risk/test_check_landscape.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_landscape as C  # noqa: E402
import threat_brief as B  # noqa: E402

base = C.sources()
failed = []


def fresh():
    s = {k: json.loads(json.dumps(v, default=str)) for k, v in base.items() if k in ('landscape', 'register', 'coverage')}
    s.update({k: (set(v) if isinstance(v, set) else v) for k, v in base.items() if k not in s})
    return s


def ta(s, tid):
    return next(t for t in s['landscape']['tracked'] if t['id'] == tid)


def ttp(s, xid):
    return next(x for x in s['landscape']['techniques'] if x['id'] == xid)


def risk(s, rid):
    return next(r for r in s['register']['risks'] if r['id'] == rid)


def eleven(s):
    t = s['landscape']['tracked']
    t.extend(dict(t[0], id=f'TA-{n}') for n in range(20, 25))


CASES = {
    'a tracked set over ten': (lambda s: (eleven(s), s['landscape']['tracking'].update(max_entries=11)), '(1)'),
    'more entries than the limit': (eleven, '(1) the tracked set holds 11'),
    'a duplicate tracked ID': (lambda s: ta(s, 'TA-02').update(id='TA-01'), '(2) TA-01: IDs'),
    'an entry neither actor nor campaign': (lambda s: ta(s, 'TA-01').update(kind='group'), 'is an actor or a campaign'),
    'an entry with no persistence': (lambda s: ta(s, 'TA-02').pop('persistence'), 'names no persistence'),
    'a requirement that does not exist': (lambda s: ta(s, 'TA-03').update(answers=[9]), 'requirements that exist'),
    'a source outside the register': (lambda s: ta(s, 'TA-04').update(sources=['a-blog']), 'sources in the threat intelligence register'),
    'a technique that is no MITRE ID': (lambda s: ta(s, 'TA-05')['techniques'].append('Prompt injection'), 'names MITRE technique IDs'),
    'an observation in a source Splunk lacks': (lambda s: ta(s, 'TA-06')['expect'][0].update({'in': ['nowhere']}), 'Splunk sources that exist'),
    'an observation with no source': (lambda s: ta(s, 'TA-01')['expect'][0].pop('in'), 'Splunk sources that exist'),
    'a technique in the wrong taxonomy': (lambda s: ttp(s, 'TTP-2029-002').update(taxonomy='ics'), 'is not a MITRE ID in the ics taxonomy'),
    'a reporter outside the register': (lambda s: ttp(s, 'TTP-2029-003').update(reported_by='a-forum'), 'a register source that reported it'),
    'an actor not tracked': (lambda s: ttp(s, 'TTP-2029-004').update(actors=['TA-99']), 'not in the tracked set'),
    'a control outside the SCTM': (lambda s: ttp(s, 'TTP-2029-001')['controls'].append('ZZ-1'), 'each in the SCTM'),
    'coverage that differs from the statement': (lambda s: ttp(s, 'TTP-2029-001').update(coverage='covered'), 'the coverage statement gives AML.T0051.001 as partial'),
    'a listed technique called not-listed': (lambda s: ttp(s, 'TTP-2029-003').update(coverage='not-listed'), 'as partial, not not-listed'),
    'a detection that does not exist': (lambda s: ttp(s, 'TTP-2029-002')['detections'].append('A detection nobody built'), 'is not a Splunk detection'),
    'a succeeding technique with no finding': (lambda s: ttp(s, 'TTP-2029-001').pop('finding'), 'would succeed, so it names'),
    'a finding on a closed entry': (lambda s: ttp(s, 'TTP-2029-001').update(finding='RISK-2029-104'), 'would succeed, so it names'),
    'a finding whose note names something else': (lambda s: risk(s, 'RISK-2028-010')['updates'][-1].update(note='No change'), 'would succeed, so it names'),
    'a verdict with no reason': (lambda s: ttp(s, 'TTP-2029-003').pop('why'), 'says why'),
    'no verdict at all': (lambda s: ttp(s, 'TTP-2029-004').pop('would_succeed'), 'says whether it would succeed'),
    'an uncovered technique kept from the gap process': (lambda s: (s['coverage'].__setitem__('AML.T0051.001', 'uncovered'), ttp(s, 'TTP-2029-001').update(coverage='uncovered'), ttp(s, 'TTP-2029-001').pop('handed_to')), 'goes to Addressing Detection Gaps'),
    'an unlisted technique kept from the gap process': (lambda s: ttp(s, 'TTP-2029-002').pop('handed_to'), 'goes to Addressing Detection Gaps'),
    'a technique with no decider': (lambda s: ttp(s, 'TTP-2029-003').pop('decider'), 'who decides it'),
    'an urgent technique the ISSM never heard': (lambda s: ttp(s, 'TTP-2029-002').update(urgent=True), 'when the ISSM was told'),
    'a threat-brief entry with no technique': (lambda s: risk(s, 'RISK-2028-001')['source'].update(route='threat-brief', ref='TTP-2029-099'), '(6) RISK-2028-001'),
    'a quarterly brief': (lambda s: s['landscape']['brief'].update(cadence='quarterly'), '(7) the brief is monthly'),
    'a brief missing a section': (lambda s: s['landscape']['brief']['sections'].pop(), "(7) the brief's sections"),
    'a charter with no pointer': (lambda s: s.update(charter=s['charter'].replace('tools/risk/landscape.yaml', 'elsewhere')), 'does not point to the landscape register'),
    'a filed brief naming an unknown technique': (lambda s: s['landscape']['briefs'].append({'month': '2099-01', 'issued': '2099-02-01', 'techniques': ['TTP-2099-001']}), '(7) brief 2099-01'),
}

errs = C.check(fresh())
print(f"{'held' if not errs else 'WRONG'}: the real register passes{'' if not errs else ': ' + '; '.join(errs)}")
if errs:
    failed.append('the real register')
for name, (mutate, want) in CASES.items():
    s = fresh()
    mutate(s)
    got = C.check(s)
    ok = any(want in e for e in got)
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(f'{name}: expected {want!r}, got {got}')

# The brief draft carries the charter's three sections and every technique of its month.
land = fresh()['landscape']
for x in land['techniques']:
    x['reported'] = '2099-03-04'
text = B.draft(land, '2099-03', '2099-01')
ok = all(f'## {h}' in text for h in land['brief']['sections']) and all(x['id'] in text for x in land['techniques']) \
    and 'quarterly threat landscape assessment' in text
print(f"{'held' if ok else 'WRONG'}: the quarter-end draft carries every section and technique")
if not ok:
    failed.append('the brief draft')
quiet = B.draft(land, '2099-04', '2099-01')
ok = 'Nothing changed since the last brief.' in quiet and 'quarterly' not in quiet
print(f"{'held' if ok else 'WRONG'}: a month with nothing new says so")
if not ok:
    failed.append('the empty brief draft')

if failed:
    sys.exit('test_check_landscape failed:\n  ' + '\n  '.join(failed))
print(f'test_check_landscape: the real register passes, {len(CASES)} broken copies fail for their own reason, and the brief drafts hold')
