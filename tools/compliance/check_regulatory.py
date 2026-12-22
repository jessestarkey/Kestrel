"""Check KESTREL's regulatory requirement register, and write its wiki page. CO-1.1.1 to CO-1.1.3.

The rules, from Section 1 of the Compliance Program Plan:
  (1) Every instrument names its basis, the authority or clause that binds KESTREL, the
      part of KESTREL it reaches, and the holdings that trigger it. Every holding triggers
      at least one instrument. Section 1's table lists every instrument by name, and the
      AI instrument is held in the AI slice. CO-1.1.1.
  (2) Every requirement belongs to a listed instrument and names the SADD outcomes, the
      provider it is inherited from, or an owned gap, never a gap alongside either. Every
      outcome is in the SADD, every control is in the SCTM, every provider is in the
      provider register, and every POA&M item it carries is open. Every instrument outside
      the AI slice has at least one requirement. CO-1.1.2.
  (3) Every gap is used, and names an owner, a route to closure, and the outcome that
      absorbs it or a POA&M item, with a target date not yet passed. CO-1.1.2.
  (4) A named position holds the watch, which sits each quarter with the AI regulatory
      watch, checks every source it lists, and was last held within the last quarter.
      The mapping was run within the last year. CO-1.1.3.
  (5) The wiki page is what this file writes from the register and the AI slice.

A date still reading DATE-PENDING counts as the demo clock until the coordinator records it.
Run from the repository root:
    python tools/compliance/check_regulatory.py [regulatory.yaml]
    python tools/compliance/check_regulatory.py --write
    python tools/compliance/check_regulatory.py --outcome DE-3.2
    python tools/compliance/check_regulatory.py --status    # each requirement's state from the board
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
PAGE = os.path.join(WIKI, 'Regulatory-Compliance-Mapping.md')
BASES = ('binding', 'contract', 'voluntary')
B = 'https://github.com/jessestarkey/Kestrel/blob/main/tools'


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def sctm_controls(text):
    """Control IDs from the SCTM's matrix rows, splitting only on unescaped pipes."""
    out = set()
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)]
        if len(cells) > 3 and re.fullmatch(r'[A-Z]{2}-\d+(\(\d+\))?', cells[1]):
            out.add(cells[1])
    return out


def load_sources():
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    return dict(
        ai=yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'regulatory.yaml'), encoding='utf-8')),
        titles={o['id']: o['title'] for o in deps['outcomes']},
        controls=sctm_controls(open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()),
        providers=set(yaml.safe_load(open(os.path.join(ROOT, 'tools', 'inherited', 'providers.yaml'), encoding='utf-8'))['providers']),
        poam={p['id']: p for p in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'poam', 'poam.yaml'), encoding='utf-8'))['items']},
        board=json.load(open(os.path.join(ROOT, 'tools', 'ssp', 'status.json'), encoding='utf-8'))['status'],
        plan=open(os.path.join(WIKI, 'Compliance-Program-Plan.md'), encoding='utf-8').read(),
        clock=datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))


def state(r, board):
    """met, in build, inherited, or gap, from the board as it stands."""
    if r.get('gap'):
        return 'gap'
    sat = r.get('satisfied_by') or []
    if not sat:
        return 'inherited'
    return 'met' if all(board.get(o) in ('Done', 'Closed') for o in sat) else 'in build'


def check(reg, src):
    errors, clock = [], src['clock']
    holdings = [h.get('id') for h in reg.get('holdings') or []]
    inst = {i.get('id'): i for i in reg.get('instruments') or []}
    s1 = src['plan'].split('## 1.', 1)[-1].split('\n## 2.', 1)[0]
    # (1) Instruments and holdings.
    for i in inst.values():
        iid = i.get('id')
        if i.get('basis') not in BASES or not all(i.get(f) for f in ('name', 'authority', 'reaches', 'triggered_by')):
            errors.append(f'(1) {iid} lacks a name, a binding, contract, or voluntary basis, its authority, its reach, or its triggers')
            continue
        for h in i['triggered_by']:
            if h not in holdings:
                errors.append(f'(1) {iid} is triggered by {h}, which is not a listed holding')
        if f"| {i['name']} |" not in s1:
            errors.append(f"(1) {i['name']} is not in Section 1's table of the Compliance Program Plan")
        if i.get('ai_slice') and iid not in {a['id'] for a in src['ai'].get('instruments') or []}:
            errors.append(f'(1) {iid} is held in the AI slice, which does not list it')
    for h in holdings:
        if not any(h in (i.get('triggered_by') or []) for i in inst.values()):
            errors.append(f'(1) holding {h} triggers no instrument')
    # (2) Requirements.
    ids = [r.get('id') for r in reg.get('requirements') or []]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f'(2) requirement {dup} appears more than once')
    gaps = {g.get('id'): g for g in reg.get('gaps') or []}
    for r in reg.get('requirements') or []:
        rid = r.get('id')
        if r.get('instrument') not in inst or not r.get('text'):
            errors.append(f'(2) {rid} names no listed instrument or has no text')
            continue
        sat, gap, inh = r.get('satisfied_by') or [], r.get('gap'), r.get('inherited')
        if bool(gap) == bool(sat or inh):
            errors.append(f'(2) {rid} must name the outcomes or provider that satisfy it, or an owned gap, and not both')
        for o in sat:
            if o not in src['titles']:
                errors.append(f'(2) {rid} names {o}, which is not a SADD outcome')
        for c in r.get('controls') or []:
            if c not in src['controls']:
                errors.append(f'(2) {rid} cites {c}, which is not in the SCTM')
        if inh and inh not in src['providers']:
            errors.append(f'(2) {rid} is inherited from {inh}, which the provider register lacks')
        if gap and gap not in gaps:
            errors.append(f'(2) {rid} names gap {gap}, which is not recorded')
        if r.get('poam') and str((src['poam'].get(r['poam']) or {}).get('status')).lower() in ('none', 'closed', 'completed'):
            errors.append(f"(2) {rid} carries {r['poam']}, which is not an open POA&M item")
    for iid, i in inst.items():
        if not i.get('ai_slice') and not any(r.get('instrument') == iid for r in reg.get('requirements') or []):
            errors.append(f'(2) {iid} is inventoried but never broken into requirements')
    # (3) Gaps.
    used = {r.get('gap') for r in reg.get('requirements') or []}
    for g in gaps.values():
        gid = g.get('id')
        if gid not in used or not g.get('owner') or not g.get('route') or not g.get('target'):
            errors.append(f'(3) gap {gid} is unused, or lacks an owner, a route, or a target')
            continue
        if not (g.get('owning_outcome') in src['titles'] or g.get('poam') in src['poam']):
            errors.append(f'(3) gap {gid} names neither an outcome that absorbs it nor a POA&M item')
        if day(g['target'], clock) < clock:
            errors.append(f'(3) gap {gid} passed its target date')
    # (4) The watch and the mapping.
    w = reg.get('watch') or {}
    aw = src['ai'].get('watch') or {}
    if not w.get('position') or not w.get('holder') or w.get('cadence') != 'Periodic (Quarterly)' \
            or w.get('combined_with') != 'GV-4.5' or aw.get('combined_with') != 'CO-1.1' or w.get('holder') != aw.get('holder'):
        errors.append('(4) the watch names no position and holder, or is not quarterly in one sitting with the AI regulatory watch')
    if not w.get('contract_notice'):
        errors.append('(4) the watch names no one who reports contract modifications')
    log = w.get('log') or []
    if not log or (clock - max(day(e['date'], clock) for e in log)).days > 92:
        errors.append('(4) the watch has not sat within the last quarter')
    for e in log:
        missed = set(w.get('sources') or []) - set(e.get('checked') or [])
        if missed or not e.get('found') or day(e['date'], clock) > clock:
            errors.append(f"(4) the sitting of {e.get('date')} skipped {sorted(missed) or 'nothing'}, records no findings, or is after the clock")
    m = reg.get('mapping') or {}
    if not m.get('run') or (clock - day(m['run'], clock)).days > 365 or m.get('cadence') != 'Periodic (Annual)':
        errors.append('(4) the mapping has not been run within the last year')
    return errors


def render(reg, src):
    inst = {i['id']: i for i in reg['instruments']}
    gaps = {g['id']: g for g in reg['gaps']}
    ai = src['ai']
    lines = ['> **Notional system.** KESTREL is fictional. This page stands in for KESTREL\'s regulatory requirement register in Confluence. '
             'The instruments are real. Their requirements are paraphrased with KESTREL\'s own identifiers, and the gaps are invented.',
             '', '# KESTREL Regulatory Compliance Mapping', '',
             'This page lists every obligation that binds KESTREL, breaks each into testable requirements, and maps each requirement to the SADD outcomes, '
             'the SCTM controls, or the provider that satisfies it. The [Compliance Program Plan, Section 1](Compliance-Program-Plan#1-regulatory-and-framework-requirement-mapping) '
             'sets the method. The AI rows are kept on the [AI Regulatory Mapping](AI-Regulatory-Mapping) page, which is the AI slice of this register.', '',
             '*Traces to CO-1.1.1, CO-1.1.2, and CO-1.1.3.*', '',
             f'**How it is kept.** The page is generated from [`regulatory.yaml`]({B}/compliance/regulatory.yaml) and the [AI slice]({B}/ai/regulatory.yaml). '
             f'A [check]({B}/compliance/check_regulatory.py) in the Validate infrastructure workflow holds every requirement to the SADD, the SCTM, the provider register, and the POA&M. '
             'A requirement is met only once every outcome behind it is Done on the board.', '',
             f"**The register.** {len(reg['instruments'])} instruments and {len(reg['requirements'])} general requirements, with {len(reg['gaps'])} owned gap(s). "
             f"The AI slice adds {len(ai['requirements'])} requirements under {len(ai['instruments'])} instruments. "
             'Each requirement\'s state is read from the project board when the check runs, with `--status`, so this page does not go stale as outcomes are built.',
             '', '---', '', '## What triggers each instrument', '', '| Holding | Instruments it brings into scope |', '|---|---|']
    for h in reg['holdings']:
        lines.append(f"| {h['text']} | {', '.join(i['name'] for i in reg['instruments'] if h['id'] in i['triggered_by'])} |")
    lines += ['', '## Instruments', '', '| Instrument | Basis | Authority | Reaches |', '|---|---|---|---|']
    lines += [f"| {i['name']} | {i['basis'].capitalize()} | {i['authority']} | {i['reaches']} |" for i in reg['instruments']]
    lines += ['', 'These are tracked here but met outside the SADD:', '', '| Obligation | Owner | Process |', '|---|---|---|']
    lines += [f"| {o['name']} | {o['owner']} | {o['process']} |" for o in reg['outside_sadd']]
    lines += ['', '## Requirements', '', '| Requirement | Instrument | Satisfied by | Controls | Open POA&M item |', '|---|---|---|---|---|']
    for r in reg['requirements']:
        if r.get('gap'):
            by = f"Gap: {gaps[r['gap']]['title']}"
        else:
            by = ', '.join([f'`{o}`' for o in r.get('satisfied_by') or []] + ([f"inherited from {r['inherited']}"] if r.get('inherited') else []))
        lines.append(f"| {r['id']}: {r['text']} | {inst[r['instrument']]['name']} | {by} | {', '.join(r.get('controls') or []) or 'None'} | {r.get('poam') or 'None'} |")
    lines += ['', '## Owned gaps', '', '| Gap | Owner | Route to closure | Target |', '|---|---|---|---|']
    lines += [f"| {g['title']} | {g['owner']} | {g['route']} | {g['target']} |" for g in reg['gaps']]
    w = reg['watch']
    lines += ['', '## The watch', '', f"The {w['position']}, {w['holder']}, holds the watch each quarter in the same sitting as the AI regulatory watch. "
              f"The {w['contract_notice'].split('(')[-1].rstrip(')')} reports each contract modification as it happens. A sitting checks these sources:", '',
              *[f'- {s}' for s in w['sources']], '', 'The inventory and the gap analysis are re-run, as a diff against this register, when:', '',
              *[f'- {t[0].upper()}{t[1:]}' for t in w['triggers']], '', '| Sitting | Found | Re-run |', '|---|---|---|']
    lines += [f"| {e['date']} | {' '.join(str(e['found']).split())} | {'Yes' if e.get('rerun') else 'No'} |" for e in w['log']]
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    argv = sys.argv[1:]
    path = next((a for a in argv if a.endswith('.yaml')), os.path.join(HERE, 'regulatory.yaml'))
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    src = load_sources()
    if '--status' in argv:
        states = [state(r, src['board']) for r in reg['requirements']]
        for r, st in zip(reg['requirements'], states):
            print(f"{r['id']}: {st}")
        print(', '.join(f'{states.count(k)} {k}' for k in ('met', 'in build', 'inherited', 'gap')))
        sys.exit(0)
    if '--outcome' in argv:
        o = argv[argv.index('--outcome') + 1]
        print('\n'.join(f"{r['id']}: {r['text']}" for r in reg['requirements'] if o in (r.get('satisfied_by') or [])) or f'{o} answers no general requirement')
        sys.exit(0)
    errors = check(reg, src)
    page = render(reg, src)
    if '--write' in argv:
        open(PAGE, 'w', encoding='utf-8', newline='\n').write(page)
    elif not os.path.exists(PAGE) or open(PAGE, encoding='utf-8').read() != page:
        errors.append('(5) the regulatory compliance mapping page is out of date; run python tools/compliance/check_regulatory.py --write')
    if errors:
        sys.exit('Regulatory requirement register check failed:\n  ' + '\n  '.join(errors))
    print(f"Regulatory requirement register: {len(reg['instruments'])} instruments, {len(reg['requirements'])} requirements, "
          f"{len(reg['gaps'])} owned gap(s), and a current quarterly watch")
