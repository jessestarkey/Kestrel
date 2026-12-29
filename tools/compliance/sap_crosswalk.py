"""Build the SCTM crosswalk in the appendix of Security Assessment Plan SAP-2029-01-R1.

The crosswalk is the plan's Control-to-Procedure Assignment Matrix. It holds one row for each
control in the scope the ISSM and the PMO ISSE reviewed (tools/compliance/sap-scope.yaml, recorded
2029-12-21), so it never adds or drops a control the reviewers did not see.

Reads:
  - tools/compliance/sap-scope.yaml: the recorded scope, implemented and inherited
  - docs/03-sadd/control-coverage.md: the SADD outcomes that claim each control (SADD 1.0)
  - tools/sctm/dispositions.py: provider portions, and the outcome that holds a control
  - tools/compliance/assessments.yaml: the calendar tier that assesses each control

Writes:
  - evidence/RK/RK-1/RK-1.5/RK-1.5.3/sap-2029-01-r1-crosswalk.md

Run from the repository root: python tools/compliance/sap_crosswalk.py [--check]

The crosswalk is frozen. SAP-2029-01-R1 was approved on SADD 1.0's claims, and SADD 1.1 takes up
SABER 2.0 (CCB-2027-217), so rebuilding would change an approved plan's appendix. With --check, it
fails when the written file differs from the approved copy's digest. It writes nothing. A new plan
revision unfreezes it by building its own crosswalk under its own name.
"""
import collections
import hashlib
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sctm'))
from dispositions import INHERITED, MET_UNCLAIMED, HELD_BY, PROVIDERS  # noqa: E402

# The approved appendix, with its line endings normalized to LF.
FROZEN = '8c84f844e40cb65616e8f8c94342d7e7651c970b4361317511866621fc6840ae'
OUT = os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.5', 'RK-1.5.3', 'sap-2029-01-r1-crosswalk.md')
PLAN = os.path.join(ROOT, 'evidence', 'RK', 'RK-1', 'RK-1.5', 'RK-1.5.3', 'delivery-sap-2029-01-r1.md')
LOCAL = {'SR-11(3)', 'SA-9(5)'}
NO_TEST = {'PL', 'PM'}

# Focus areas in the SABER's reading order, with the plan section that assesses each, the
# environments its tests reach (plan Section 3), and the assessors who cover it (plan Section 2).
ENVIRONMENTS = ['Cloud', 'Data center', 'Alternate site', 'Fleet', 'AI models', 'Records']
ASSESSORS = ['Cloud and identity', 'Data center and fleet', 'AI', 'Lead']
CI, DF = 'Cloud and identity', 'Data center and fleet'
FOCUS = collections.OrderedDict([
    ('ID', ('Identity', '5.1', ['Cloud', 'Data center'], [CI])),
    ('DI', ('Device and Infrastructure', '5.2', ['Cloud', 'Data center', 'Alternate site', 'Fleet'], [CI, DF])),
    ('NE', ('Network and Environment', '5.3', ['Cloud', 'Data center', 'Fleet'], [CI, DF])),
    ('AP', ('Application', '5.4', ['Cloud'], [CI])),
    ('AI', ('Artificial Intelligence', '5.5', ['AI models'], ['AI'])),
    ('DA', ('Data', '5.6', ['Cloud', 'Data center', 'Alternate site'], [CI, DF])),
    ('DE', ('Detection', '6.1', ['Cloud', 'Data center'], [CI, DF])),
    ('RS', ('Response', '6.2', ['Cloud', 'Data center'], [CI, DF])),
    ('RC', ('Recovery', '6.3', ['Cloud', 'Data center', 'Alternate site'], [CI, DF])),
    ('GV', ('Governance', '7.1', ['Records'], ['Lead'])),
    ('RK', ('Risk', '7.2', ['Records'], ['Lead'])),
    ('CO', ('Compliance', '7.3', ['Records'], ['Lead'])),
])
# The two local procedures name where their tests run (plan Appendix, Local Assessment Procedures).
ENVIRONMENT_OVERRIDE = {'SR-11(3)': ['Fleet'], 'SA-9(5)': ['Cloud']}
ASSESSOR_OVERRIDE = {'SR-11(3)': [DF]}


def union(lists, order):
    seen = {x for l in lists for x in l}
    return ', '.join(x for x in order if x in seen)


def key(c):
    m = re.match(r'([A-Z]{2})-(\d+)(?:\((\d+)\))?$', c)
    return (m[1], int(m[2]), int(m[3] or 0))


def claims():
    out = {}
    for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
        m = re.match(r'\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| (Full|Partial) \| ([^|]+) \|', line)
        if m:
            out[m[1]] = (m[2], [o.strip() for o in m[3].split(',')])
    return out


def tiers():
    data = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'compliance', 'assessments.yaml'), encoding='utf-8'))
    return data['tiers']


def tier_for(c, all_tiers):
    names = [t['id'] for t in all_tiers if c in (t.get('controls') or [])]
    names += [t['id'] for t in all_tiers if t.get('kind') == 'yearly' and c[:2] in (t.get('families') or [])]
    return ', '.join(names)


def outcomes_for(c, claimed):
    if c in claimed:
        return claimed[c][1], claimed[c][0]
    if c in HELD_BY:
        return [HELD_BY[c][0]], 'Held'
    if c in MET_UNCLAIMED:
        return [MET_UNCLAIMED[c][0]], 'Held'
    return [], ''


def providers_for(c):
    prov = INHERITED.get(c) or INHERITED.get(c[:2])
    return ', '.join(PROVIDERS[p][0] for p in prov[0]) if prov else ''


def build():
    scope = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'compliance', 'sap-scope.yaml'), encoding='utf-8'))
    claimed, all_tiers = claims(), tiers()
    rows, per_area, multi = [], collections.Counter(), 0
    for c in sorted(scope['implemented'], key=key):
        outs, claim = outcomes_for(c, claimed)
        areas = [a for a in FOCUS if any(o.startswith(a + '-') for o in outs)]
        if not areas:
            raise SystemExit(f'{c} is in the recorded scope but no SADD outcome claims or holds it')
        multi += len(areas) > 1
        for a in areas:
            per_area[a] += 1
        prov = providers_for(c)
        rows.append([
            c,
            ', '.join(f'{FOCUS[a][0]} ({FOCUS[a][1]})' for a in areas),
            ', '.join(f'`{o}`' for o in outs) + (f' ({claim})' if claim else ''),
            'Examine, interview' if c[:2] in NO_TEST else 'Examine, interview, test',
            'Local, Appendix' if c in LOCAL else 'SP 800-53A Rev 5',
            union([ENVIRONMENT_OVERRIDE.get(c) or FOCUS[a][2] for a in areas], ENVIRONMENTS),
            union([ASSESSOR_OVERRIDE.get(c) or FOCUS[a][3] for a in areas], ASSESSORS) + (f'. Provider portion: {prov}' if prov else ''),
            tier_for(c, all_tiers),
        ])
    inherited = []
    for c in sorted(scope['inherited'], key=key):
        inherited.append([c, providers_for(c) or 'See the SCTM row', 'Examine the provider package',
                          'Inherited Control Validation (`GV-5.12`), the four acceptance terms', 'Lead',
                          'When each provider renews'])

    lines = []
    w = lines.append
    w('# SAP-2029-01-R1 Appendix: SCTM Crosswalk')
    w('')
    w('> **Notional system.** KESTREL is fictional. This matrix shows how an assessment plan assigns each control in its '
      'recorded scope to the SADD outcomes, procedures, environments, and assessors that assess it.')
    w('')
    w('*Generated by `tools/compliance/sap_crosswalk.py` from the scope recorded on 2029-12-21 '
      '(`tools/compliance/sap-scope.yaml`), the SADD 1.0 control coverage, the SCTM dispositions, and the assessment '
      'calendar\'s tiers. Edit those, not this page.*')
    w('')
    w('This is the Control-to-Procedure Assignment Matrix of [SAP-2029-01-R1](delivery-sap-2029-01-r1.md). Each row\'s '
      'focus areas come from the SADD outcomes that claim the control, so a control claimed in several focus areas '
      'appears in each plan section that assesses one of its slices. The SAR records one determination for it, made '
      'once every slice is assessed.')
    w('')
    w('## Summary')
    w('')
    w('| Focus area | Plan section | Controls assessed, in whole or in part |')
    w('|---|---|---|')
    for a, (name, sec, _, _) in FOCUS.items():
        w(f'| {name} | {sec} | {per_area[a]} |')
    w('')
    w(f'The recorded scope holds {len(rows)} implemented controls and {len(inherited)} inherited ones. '
      f'{multi} implemented controls are claimed in more than one focus area.')
    w('')
    w('## Implemented Controls')
    w('')
    w('| Control | Focus areas (plan section) | SADD outcomes | Methods available | Procedure source | Environment | Assessor | Calendar tier |')
    w('|---|---|---|---|---|---|---|---|')
    for r in rows:
        w('| ' + ' | '.join(r) + ' |')
    w('')
    w('## Inherited Controls')
    w('')
    w('| Control | Provider | Method | Procedure source | Assessor | When |')
    w('|---|---|---|---|---|---|')
    for r in inherited:
        w('| ' + ' | '.join(r) + ' |')
    return '\n'.join(lines) + '\n', per_area, len(rows), len(inherited), multi


def plan_counts_agree(per_area):
    """Each focus area section of the plan states its control count, which must be the crosswalk's."""
    plan = open(PLAN, encoding='utf-8').read()
    errors = []
    for a, (name, sec, _, _) in FOCUS.items():
        m = re.search(rf'### {re.escape(sec)} {re.escape(name)}\s+\*Assesses [^*]*?, (\d+) controls', plan)
        if not m:
            errors.append(f'Section {sec} {name} states no control count')
        elif int(m[1]) != per_area[a]:
            errors.append(f'Section {sec} {name} states {m[1]} controls, the crosswalk gives {per_area[a]}')
    return errors


def main():
    """Hold the written appendix to the approved copy. build() stays as the record of how it was made."""
    current = open(OUT, 'rb').read().replace(b'\r\n', b'\n') if os.path.exists(OUT) else b''
    if hashlib.sha256(current).hexdigest() != FROZEN:
        print('FAIL: evidence/RK/RK-1/RK-1.5/RK-1.5.3/sap-2029-01-r1-crosswalk.md differs from the approved SAP-2029-01-R1 appendix')
        sys.exit(1)
    print('OK: the SAP-2029-01-R1 crosswalk matches the approved appendix, frozen on SADD 1.0 (CCB-2027-217)')


if __name__ == '__main__':
    main()
