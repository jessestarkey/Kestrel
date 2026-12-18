"""Check the AI regulatory mapping, and write its wiki page. GV-4.5.1 to GV-4.5.3.

The rules, from the AI/ML Governance Charter's Section 5:
  (1) Every instrument states whether it binds KESTREL or was adopted voluntarily, and on
      what authority. The charter's Section 5 table lists the same instruments.
  (2) Every requirement belongs to a listed instrument, reaches a known scope, and names
      either the outcomes that satisfy it or an owned gap, not both. Every outcome it
      names is a SADD outcome. An unmet binding requirement names its POA&M item. GV-4.5.1.
  (3) Every gap is used, names an owner and KESTREL's position, and was re-recorded within
      the last year. The charter's gap table names the same owners.
  (4) The trace runs both ways. The wiki page's reverse index, from each outcome to the
      requirements it answers, is generated from the same rows as the forward one, and the
      committed page is what this file writes. GV-4.5.2.
  (5) The mapping was run within the last year, and the requirements each use case was
      found in scope of still match its criteria in the use case inventory. A use case
      whose scope changed fails until the mapping is re-run. GV-4.5.3.
  (6) A named position holds the watch, which sat within the last quarter and runs with
      Regulatory Compliance Mapping's general watch. GV-4.5.3.

Run from the repository root:
    python tools/ai/check_regulatory.py [regulatory.yaml]
    python tools/ai/check_regulatory.py --write          # rewrite the wiki page
    python tools/ai/check_regulatory.py --outcome AI-1.7 # the requirements an outcome answers
    python tools/ai/check_regulatory.py --requirement RMF-MEASURE-2.7
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
PAGE = os.path.join(WIKI, 'AI-Regulatory-Mapping.md')
SCOPES = ('all', 'acts', 'affects_flight', 'personal', 'foundation')
B = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/ai'


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def in_scope(scope, u):
    c = u.get('criteria') or {}
    return {'all': True, 'acts': c.get('acts', 'none') != 'none', 'affects_flight': bool(c.get('affects_flight')),
            'personal': 'personal' in (c.get('data') or []), 'foundation': 'foundation' in (u.get('models') or [])}[scope]


def scope_now(reg, uses):
    return {u['id']: [r['id'] for r in reg['requirements'] if r.get('applies_to') in SCOPES and in_scope(r['applies_to'], u)]
            for u in uses['use_cases'] if u.get('status') != 'retired'}


def reverse(reg):
    rev = {}
    for r in reg['requirements']:
        for o in r.get('satisfied_by') or []:
            rev.setdefault(o, []).append(r['id'])
    return dict(sorted(rev.items(), key=lambda kv: [int(x) if x.isdigit() else x for x in re.split(r'[-.]', kv[0])]))


def render(reg, titles):
    inst = {i['id']: i for i in reg['instruments']}
    gaps = {g['id']: g for g in reg['gaps']}
    lines = ['> **Notional system.** KESTREL is fictional. This page stands in for the AI rows of KESTREL\'s regulatory mapping register. '
             'The decomposition and positions are invented. NIST AI RMF subcategories are quoted from NIST AI 100-1, and the other instruments are paraphrased.',
             '', '# KESTREL AI Regulatory Mapping', '',
             'This page maps each AI framework, directive, and departmental policy that reaches KESTREL to the SADD outcomes that satisfy it. '
             'It is the AI slice of the Compliance focus area\'s regulatory mapping register (`CO-1.1`), not a second register. '
             'The [AI/ML Governance Charter, Section 5](AI-ML-Governance-Charter#5-aiml-regulatory-and-framework-mapping) sets the rules it follows.', '',
             '**NIST Control Mapping:** None. The SABER declines a mapping for this outcome, since its subject is the AI framework landscape rather than one control.', '',
             '*Traces to GV-4.5.1, GV-4.5.2, and GV-4.5.3.*', '',
             f'**How it is kept.** The page is generated from [`regulatory.yaml`]({B}/regulatory.yaml). A [check]({B}/check_regulatory.py) in the Validate '
             'infrastructure workflow confirms that every requirement names real outcomes or an owned gap, that the mapping still matches each use case\'s scope, '
             'and that the quarterly watch is current. The SCTM governs how each control is implemented. This page governs only which external requirement an outcome answers.',
             '', '---', '', '## Instruments', '', '| Instrument | Basis | Authority |', '|---|---|---|']
    lines += [f"| {i['name']} | {i['basis'].capitalize()} | {i['authority']} |" for i in reg['instruments']]
    lines += ['', '## Requirements to outcomes', '', '| Requirement | Instrument | Reaches | Satisfied by |', '|---|---|---|---|']
    for r in reg['requirements']:
        sat = f"Gap: {gaps[r['gap']]['title']}" if r.get('gap') in gaps else ', '.join(f'`{o}`' for o in r.get('satisfied_by') or [])
        lines.append(f"| {r['id']}: {r['text']} | {inst[r['instrument']]['name'].split(' (')[0].split(',')[0]} | {r['applies_to'].replace('_', ' ')} | {sat} |")
    lines += ['', '## Outcomes to requirements', '', 'A change to an outcome below reaches the requirements beside it, which the PMO ISSE re-checks in the same change.', '',
              '| Outcome | Requirements it answers |', '|---|---|']
    lines += [f"| `{o}` {titles.get(o, '')} | {', '.join(ids)} |" for o, ids in reverse(reg).items()]
    lines += ['', '## Owned gaps', '', '| Gap | Owner | KESTREL\'s position | Requirements |', '|---|---|---|---|']
    lines += [f"| {g['title']} | {g['owner']} | {g['position']} | {', '.join(r['id'] for r in reg['requirements'] if r.get('gap') == g['id'])} |" for g in reg['gaps']]
    lines += ['', '## Use cases in scope']
    every = set.intersection(*(set(ids) for ids in reg['mapping']['in_scope'].values()))
    lines += ['', f"Every use case is in scope of the {len(every)} requirements that reach all of them. The table lists only those it adds.", '',
              '| Use case | Further requirements in scope |', '|---|---|']
    lines += [f"| {u} | {', '.join(i for i in ids if i not in every) or 'None'} |" for u, ids in reg['mapping']['in_scope'].items()]
    w = reg['watch']
    lines += ['', '## The watch', '', f"The {w['position']}, {w['holder']}, watches the AI policy landscape each quarter, with Regulatory Compliance Mapping's general watch (`{w['combined_with']}`). "
              f"A sitting checks {', '.join(w['sources'][:-1])}, and {w['sources'][-1]}. It re-runs the mapping on any of these:", '', *[f'- {t[0].upper()}{t[1:]}.' for t in w['triggers']], '',
              '| Sitting | Found | Mapping re-run |', '|---|---|---|']
    lines += [f"| {e['date']} | {e['found']} | {'Yes' if e.get('rerun') else 'No'} |" for e in w['log']]
    return '\n'.join(lines) + '\n'


def check(reg, uses, outcomes, charter, clock):
    errors = []
    inst = {i.get('id'): i for i in reg.get('instruments') or []}
    s5 = charter.split('## 5.', 1)[-1].split('\n## 6.', 1)[0]
    # (1) Instruments.
    for i in inst.values():
        if i.get('basis') not in ('binding', 'voluntary') or not i.get('authority') or not i.get('name'):
            errors.append(f"(1) instrument {i.get('id')} lacks a name, a binding or voluntary basis, or its authority")
        elif f"| {i['name'].split(' (')[0]} |" not in s5:
            errors.append(f"(1) instrument {i['name']} is not in the charter's Section 5 table")
    gaps = {g.get('id'): g for g in reg.get('gaps') or []}
    ids = [r.get('id') for r in reg.get('requirements') or []]
    for dup in {i for i in ids if ids.count(i) > 1}:
        errors.append(f'(2) requirement {dup} appears more than once')
    # (2) Requirements.
    for r in reg.get('requirements') or []:
        rid = r.get('id')
        if r.get('instrument') not in inst or r.get('applies_to') not in SCOPES or not r.get('text'):
            errors.append(f'(2) {rid} names no listed instrument, known scope, or text')
            continue
        sat, gap = r.get('satisfied_by') or [], r.get('gap')
        if bool(sat) == bool(gap):
            errors.append(f'(2) {rid} must name either the outcomes that satisfy it or an owned gap')
        for o in sat:
            if o not in outcomes:
                errors.append(f'(2) {rid} names {o}, which is not a SADD outcome')
        if gap and gap not in gaps:
            errors.append(f'(2) {rid} names gap {gap}, which is not recorded')
        if gap and inst[r['instrument']].get('basis') == 'binding' and not r.get('poam'):
            errors.append(f'(2) {rid} is an unmet binding requirement with no POA&M item')
    # (3) Gaps.
    used = {r.get('gap') for r in reg.get('requirements') or []}
    for g in gaps.values():
        if g.get('id') not in used or not g.get('owner') or not g.get('position') or not g.get('recorded'):
            errors.append(f"(3) gap {g.get('id')} is unused, or lacks an owner, a position, or a recorded date")
        elif (clock - day(g['recorded'], clock)).days > 365 or day(g['recorded'], clock) > clock:
            errors.append(f"(3) gap {g['id']} has not been re-recorded within the last year")
        elif f"| {g['owner']} |" not in s5:
            errors.append(f"(3) gap {g['id']} is owned by {g['owner']}, which the charter's gap table does not name")
    # (5) The mapping and each use case's scope.
    m = reg.get('mapping') or {}
    if not m.get('run') or (clock - day(m['run'], clock)).days > 365 or m.get('cadence') != 'Periodic (Annual)':
        errors.append('(5) the mapping has not been run within the last year')
    now = scope_now(reg, uses)
    recorded = m.get('in_scope') or {}
    for uid in sorted(set(now) | set(recorded)):
        if sorted(now.get(uid, [])) != sorted(recorded.get(uid) or []):
            errors.append(f'(5) {uid}\'s scope has changed since the mapping was run '
                          f'(now also {sorted(set(now.get(uid, [])) - set(recorded.get(uid) or []))}, no longer {sorted(set(recorded.get(uid) or []) - set(now.get(uid, [])))}). Re-run the mapping')
    # (6) The watch.
    w = reg.get('watch') or {}
    if not w.get('position') or not w.get('holder') or w.get('cadence') != 'Periodic (Quarterly)' or w.get('combined_with') != 'CO-1.1':
        errors.append('(6) the watch names no position and holder, or is not quarterly with Regulatory Compliance Mapping\'s watch')
    log = w.get('log') or []
    if not log or (clock - max(day(e['date'], clock) for e in log)).days > 92:
        errors.append('(6) the watch has not sat within the last quarter')
    for e in log:
        if not e.get('checked') or not e.get('found') or day(e['date'], clock) > clock:
            errors.append(f"(6) the sitting of {e.get('date')} records no sources checked or findings, or is after the clock")
    return errors


if __name__ == '__main__':
    argv = sys.argv[1:]
    path = next((a for a in argv if a.endswith('.yaml')), os.path.join(HERE, 'regulatory.yaml'))
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    titles = {o['id']: o['title'] for o in deps['outcomes']}
    if '--outcome' in argv:
        o = argv[argv.index('--outcome') + 1]
        print('\n'.join(f"{r['id']}: {r['text']}" for r in reg['requirements'] if o in (r.get('satisfied_by') or [])) or f'{o} answers no AI requirement')
        sys.exit(0)
    if '--requirement' in argv:
        q = next((r for r in reg['requirements'] if r['id'] == argv[argv.index('--requirement') + 1]), None)
        print(', '.join(f"{o} {titles.get(o, '')}" for o in q.get('satisfied_by') or []) or f"Gap: {q['gap']}" if q else 'No such requirement')
        sys.exit(0)
    uses = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
    charter = open(os.path.join(WIKI, 'AI-ML-Governance-Charter.md'), encoding='utf-8').read()
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    errors = check(reg, uses, set(titles), charter, clock)
    page = render(reg, titles)
    if '--write' in argv:
        open(PAGE, 'w', encoding='utf-8', newline='\n').write(page)
    elif not os.path.exists(PAGE) or open(PAGE, encoding='utf-8').read() != page:
        errors.append('(4) the regulatory mapping page is out of date; run python tools/ai/check_regulatory.py --write')
    if errors:
        sys.exit('AI regulatory mapping check failed:\n  ' + '\n  '.join(errors))
    print(f"AI regulatory mapping: {len(reg['instruments'])} instruments, {len(reg['requirements'])} requirements traced both ways to "
          f"{len(reverse(reg))} outcomes, {len(reg['gaps'])} owned gaps, and a current quarterly watch")
