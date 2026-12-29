"""Build the KESTREL Security Implementation Plan in docs/04-sip/.

Usage (from the kestrel repo root):
    python tools/sip/build.py [--framework PATH]

Scoping comes from tools/saberlib.py, so the plan carries exactly the SADD's
in-scope outcomes. Product, team, phase, and dependency choices come from
selections.py and catalog.py. Activity metadata is carried from the SABER.
"""
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import saberlib as S
from saberlib import REPO, PILLAR, parse, scope
from catalog import PRODUCTS, CONTRACTS, GOV, OSS, SRC
from selections import CAP, OUT, PINS, NA, RERATE, ONE, SHARED, STRICT, EXCEPT, REVIEW, POST_ATO

ap = argparse.ArgumentParser()
ap.add_argument('--framework', default=os.path.join(os.path.dirname(REPO), 'security-framework'))
args = ap.parse_args()
S.init(args.framework)
DOCS = os.path.join(REPO, 'docs', '04-sip')
SADD = '../03-sadd'

# Phase -> (name, start, end, funding status)
PHASES = {
    1: ('Foundation', '2027-01-01', '2028-06-30', 'Funded (FY27 base RDT&E and O&M, and FY28 base for the extension)'),
    2: ('Protect and Operate', '2028-07-01', '2028-12-31', 'Funded (FY28 and FY29 base RDT&E and O&M)'),
    3: ('Mission, AI, and Fleet', '2029-01-01', '2029-06-30', 'Pending approval (FY29 RDT&E and O&M increment)'),
    4: ('Maturity', '2029-07-01', '2029-12-31', 'Unfunded (FY29 and FY30 request)'),
    # Added under CCB-2027-217 for the activities SABER 2.0 added after the ATO decision.
    5: ('SABER 2.0 Increment', '2030-09-01', '2031-06-30', 'Funded (FY30 and FY31 base O&M)'),
}
# Re-baselined on 2027-09-30, decision CCB-2027-019: Phase 1 extended nine months, and
# the later phases and the ATO decision moved with it.
# Fiscal years each phase spans. The federal fiscal year starts on 1 October.
FY = {1: ['FY27', 'FY28'], 2: ['FY28', 'FY29'], 3: ['FY29'], 4: ['FY29', 'FY30'], 5: ['FY30', 'FY31']}
# Work due by the ATO decision must be ready two months early, so the SCA can assess it.
ASSESS_READY = '2029-04-30'
# Each record carries its story's status from the board snapshot, in the template's
# terms, so the plan shows what teams are working to (GV-5.2.3).
BOARD = json.load(open(os.path.join(REPO, 'tools', 'ssp', 'status.json'), encoding='utf-8'))
STATUS = {'Backlog': 'Not Started', 'Ready': 'Not Started', 'In Progress': 'In Progress', 'Blocked': 'Blocked',
          'Done': 'Delivered', 'Closed': 'Delivered'}
SEC6 = 'index.md#6-contracting-and-procurement-cross-references'
# The application security gap register, carried in AP-1.1's record. AP-1.1.2 to AP-1.1.4.
GAPS_OUTCOME = 'AP-1.1'


def gap_table():
    import yaml
    g = yaml.safe_load(open(os.path.join(HERE, 'capability-gaps.yaml'), encoding='utf-8'))
    teams = {**g['teams'], 'program': 'Program-wide'}
    b = g['budget']
    rows = ['', '**Capability Gaps:** ranked for closure, from [the gap register]'
            '(https://github.com/jessestarkey/Kestrel/blob/main/tools/sip/capability-gaps.yaml). Costs are in thousands of dollars.', '',
            '| Rank | Gap | Outcome | Team | Gap description | Impact | Owner | Target | One-time | Recurring |',
            '|---|---|---|---|---|---|---|---|---|---|']
    for x in sorted(g['gaps'], key=lambda x: x['rank']):
        r = x['resourcing']
        rows.append(f"| {x['rank']} | {x['id']} | {x['outcome']} | {teams[x['team']]} | {x['gap']} | {x['impact']} | {x['owner']} "
                    f"| {x['target']} | {r['one_time_k']} | {r['recurring_k']} |")
    rows += ['', f"**Budget Line:** {b['line']}, a discrete line item in the {b['submission']}, held by the {b['owner']}: "
             f"{b['one_time_k']}K one-time and {b['recurring_k']}K a year, the gaps' totals."]
    return rows


# The zero trust roadmap, carried in GV-1.6's record. GV-1.6.2.
ZT_OUTCOME = 'GV-1.6'


def zt_table():
    import yaml
    sys.path.insert(0, os.path.join(REPO, 'tools', 'governance'))
    import check_zero_trust
    return check_zero_trust.sip_rows(yaml.safe_load(open(os.path.join(REPO, 'tools', 'governance', 'zero-trust.yaml'), encoding='utf-8')))


def series(xs):
    return xs[0] if len(xs) == 1 else f'{xs[0]} and {xs[1]}' if len(xs) == 2 else ', '.join(xs[:-1]) + ', and ' + xs[-1]


def funding(team, fys, phases):
    if 'SCA' in team or team.startswith('Program Office'):
        line = 'program management'
    elif team.startswith('Fleet Operations'):
        line = 'RDT&E, fleet integration'
    elif team.startswith(('ML Team', 'Mission', 'Data Team')):
        line = 'RDT&E, mission and ML'
    elif 'Fleet Operations' in team and 'FY28' in fys:
        line = 'O&M, platform and security operations, with the fleet slice as RDT&E fleet integration'
    elif any(t in team for t in ('ML Team', 'Mission', 'Data Team')):
        line = 'RDT&E, mission and ML'
    else:
        line = 'O&M, platform and security operations'
    return (f"{series(fys)} {line}" + (', with the Phase 3 share pending approval' if 3 in phases else '')
            + (', with the Phase 4 share unfunded' if 4 in phases else '')
            + (', with the Phase 5 share in the SABER 2.0 increment' if 5 in phases else ''))


def contracting(keys):
    ids, gov, oss, src = [], False, False, False
    for k in keys:
        c = PRODUCTS[k][1]
        if c == GOV:
            gov = True
        elif c == OSS:
            oss = True
        elif c == SRC:
            src = True
        elif c not in ids:
            ids.append(c)
    parts = [f'[{c}]({SEC6})' for c in ids]
    extra = [x for x, f in (('government-furnished', gov), ('open source', oss), ('source-available', src)) if f]
    if not parts:
        return 'None. ' + series(extra).capitalize() + ', so no new contract is needed.'
    s = ', '.join(parts)
    return s + (f', plus {series(extra)} components' if extra else '')


def level(a):
    m = re.match(r'Level (\d)', ' '.join(a['f'].get('Maturity Model', [''])))
    return int(m.group(1)) if m else None


def cell(a, f):
    v = ' '.join(a['f'].get(f, [''])).strip()
    if f == 'Maturity Model':
        v = re.sub(r'\s*\(.*\)$', '', v)
    return v


ACT_COLS = ['Control Type', 'Cross-Cutting Discipline', 'Maturity Model', 'ConMon Activity',
            'Level of Effort', 'Cost', 'Time Estimation']
os.makedirs(DOCS, exist_ok=True)
inherited = collections.defaultdict(list)
used_na = set(); used_pins = set(); act_count = collections.Counter()
starts = {}; dep_refs = {}; l1_last = {}; act_phase = {}
graph = {'outcomes': [], 'focus_areas': {}, 'capabilities': {}, 'activities': {}}
stats = []; contract_use = collections.defaultdict(list); phase_count = collections.Counter()
phase_fa = collections.defaultdict(collections.Counter); warnings = []
state = collections.defaultdict(collections.Counter)
for fname in sorted(os.listdir(S.FW)):
    m = re.match(r'(0[2-9]|1[0-3])-saber-(.+)\.md$', fname)
    if not m:
        continue
    pillar = PILLAR[m.group(1)]
    fa, caps = parse(os.path.join(S.FW, fname))
    code = fa.split(':')[0].strip()
    sadd_file = f'{SADD}/{m.group(1)}-{m.group(2)}.md'
    body = [f'# {fa}', '',
            f'*KESTREL Security Implementation Plan, Section 4 ({pillar}). Each record implements the outcome of the same ID in the '
            f'[SADD]({sadd_file}), which holds its design intent and control mapping. See the [index](index.md) for the phases, '
            'issue tracker mapping, and contracts. Activity-level metadata is carried from the SABER.*', '']
    n = acts = 0
    for cap in caps:
        cid = cap['title'].split(':')[0].strip()
        recs = []
        for o in cap['outcomes']:
            ok, *_ = scope(o)
            if not ok:
                continue
            oid, ot = [x.strip() for x in o['title'].split(':', 1)]
            sel = dict(CAP[cid]); sel.update(OUT.get(oid, {}))
            # Tailoring copied from the capability usually describes a sibling, not this outcome.
            if sel['tailoring'] == CAP[cid]['tailoring'] and oid not in SHARED:
                inherited[code].append(oid)
            # Each activity takes a phase from its maturity level: Level 1 keeps the
            # outcome's base phase, Level 2 waits for Phase 2 at the earliest, and
            # Level 3 waits for Phase 4. A pin in selections.PINS overrides that.
            base = sel['phase']
            aph = {}
            for a in o['acts']:
                aid = a['title'].split(':')[0].strip()
                if aid in NA:
                    used_na.add(aid); continue
                lv = level(a)
                p = {1: base, 2: max(base, 2), 3: 4}.get(lv, base)
                if aid in PINS:
                    p = PINS[aid][0]; used_pins.add(aid)
                # The SABER added the POST_ATO activities after the ATO decision, so they cannot be due by it.
                if lv == 1 and p > 3 and aid not in POST_ATO:
                    sys.exit(f'{aid} is Maturity Level 1, required for ATO, but lands in Phase {p}')
                aph[aid] = p; act_phase[aid] = p
                graph['activities'][aid] = {'title': a['title'].split(':', 1)[1].strip(), 'phase': p, 'level': lv}
                act_count[p] += 1
                # A yearly review pinned past the first build does not hold up dependents, and
                # neither does an activity the SABER added after its dependents were delivered.
                if lv == 1 and PINS.get(aid, (0, ''))[1] != REVIEW and aid not in POST_ATO:
                    l1_last[oid] = max(l1_last.get(oid, 0), p)
            phase = min(aph.values())
            starts[oid] = phase; dep_refs[oid] = re.findall(r'\b([A-Z]{2}-\d+(?:\.\d+){0,2})\b', sel['deps'])
            recs.append((o, oid, ot, sel, phase, aph))
        if not recs:
            continue
        body += [f"## {cap['title']}", '']
        graph['focus_areas'][code] = {'title': fa.split(':', 1)[1].strip(), 'pillar': pillar}
        graph['capabilities'][cid] = cap['title'].split(':', 1)[1].strip()
        for o, oid, ot, sel, phase, aph in recs:
            n += 1; phase_count[phase] += 1; phase_fa[phase][code] += 1
            state[code][STATUS.get(BOARD['status'].get(oid), 'Not Started')] += 1
            for k in sel['tools']:
                c = PRODUCTS[k][1]
                if c not in (GOV, OSS, SRC) and oid not in contract_use[c]:
                    contract_use[c].append(oid)
            pname = PHASES[phase][0]
            # A record whose fleet slice waits for Phase 3 stays open through it, via 'through'.
            last = max(max(aph.values()), sel.get('through', 0)); end = sel.get('target') or (ASSESS_READY if last == 3 else PHASES[last][2])
            # The dependency graph page reads these from docs/04-sip/dependencies.json.
            ext = [] if sel['deps'].strip().startswith('None') else [
                x.strip() for x in sel['deps'].split(',')
                if x.strip() and not re.fullmatch(r'[A-Z]{2}-\d+(?:\.\d+){0,2}', x.strip())
                and not x.strip().startswith("The SADD's")]
            graph['outcomes'].append({'id': oid, 'title': ot, 'fa': code, 'cap': cid, 'team': sel['team'],
                                      'start': phase, 'last': last, 'l1': l1_last.get(oid, phase),
                                      'deps': dep_refs[oid], 'external': ext, 'deps_text': sel['deps']})
            span = f'Phase {phase}, {pname}' + (f', with work through Phase {last}' if last > phase else '')
            fys = sorted({y for p in list(aph.values()) + [last] for y in FY[p]})
            body += [f'### {oid}: {ot}', '',
                     f"**Selected Tool / Product / Service:** {', '.join(PRODUCTS[k][0] for k in sel['tools'])}", '',
                     f"**Environment-Specific Tailoring:** {sel['tailoring']}", '',
                     f"**Accountable Team:** {sel['team']}", '',
                     f"**Dependencies:** {sel['deps']}", '',
                     f"**Funding Line:** {funding(sel['team'], fys, set(aph.values()) | {last})}", '',
                     f'**Rollout Phase:** {span}', '',
                     f'**Target Date / Sprint:** {end}', '',
                     f"**Contracting / Procurement Reference:** {contracting(sel['tools'])}", '',
                     f"**Status:** {STATUS.get(BOARD['status'].get(oid), 'Not Started')}", '',
                     '**Activity-Level Metadata:**', '',
                     '| Activity | Phase | ' + ' | '.join(ACT_COLS) + ' |', '|---|---|' + '---|' * len(ACT_COLS)]
            for a in o['acts']:
                acts += 1
                aid = a['title'].split(':')[0].strip()
                if aid in NA:
                    body.append(f"| {a['title']} | N/A | " + ' | '.join(cell(a, f) for f in ACT_COLS) + ' |'); continue
                pin = ' (pinned)' if aid in PINS else ''
                rr = RERATE.get(aid, ({}, ''))[0]
                cells = [f'{rr[f]} (re-rated)' if f in rr else cell(a, f) for f in ACT_COLS]
                body.append(f"| {a['title']} | {aph[aid]}{pin} | " + ' | '.join(cells) + ' |')
            pinned = [aid for aid in aph if aid in PINS]
            if pinned:
                # Activities pinned for the same reason share one sentence.
                groups = collections.OrderedDict()
                for aid in pinned:
                    groups.setdefault(PINS[aid][1], []).append(aid)
                body += ['', '**Pinned:** ' + ' '.join(f'{series(ids)}: {r}' for r, ids in groups.items())]
            rerated = [aid for aid in aph if aid in RERATE]
            if rerated:
                body += ['', '**Re-rated:** ' + ' '.join(f'{aid}: {RERATE[aid][1]}' for aid in rerated)]
            exc = [aid for aid in aph if aid in EXCEPT]
            if exc:
                body += ['', '**Exception:** ' + ' '.join(f'{aid}: {EXCEPT[aid]}' for aid in exc)]
            na = [a['title'].split(':')[0].strip() for a in o['acts'] if a['title'].split(':')[0].strip() in NA]
            if na:
                body += ['', '**Not applicable:** ' + ' '.join(f'{aid}: {NA[aid]}' for aid in na)]
            if oid == GAPS_OUTCOME:
                body += gap_table()
            if oid == ZT_OUTCOME:
                body += zt_table()
            body.append('')
    out = f'{m.group(1)}-{m.group(2)}.md'
    open(os.path.join(DOCS, out), 'w', encoding='utf-8', newline='\n').write('\n'.join(body))
    stats.append((pillar, fa, code, out, n, acts))
    print(f'{out:36} records {n:3} activities {acts:4}')

# Index
src = open(os.path.join(HERE, 'index.src.md'), encoding='utf-8').read()
codes = [s[2] for s in stats]
ph = ['| Phase | Target Timeframe | Dependencies Satisfied / Rationale | Funding Status | Major Outcomes in This Phase |',
      '|---|---|---|---|---|']
RATIONALE = {
    1: 'Builds what everything else assumes, namely the landing zone and hubs, identity and privileged access, keys and PKI, the pipeline, logging into the security monitoring platform, backups on the four-hour recovery objective, an interim IRP, and the governance bodies and core plans.',
    2: 'Needs Phase 1 identity, keys, pipeline, and logging. Hardens and watches the estate, and adds application security gates, data protection, the remaining backups and recovery, detection content, and incident response. Stands up the data curation path and the training pipeline.',
    3: 'Needs Phase 2 gates and detection. Runs AI Cyber T&E and Certification to Field for the first models. Builds serving guardrails, retraining, and the fleet and ground segment controls. Ends with the SCA assessment and the ATO decision.',
    4: 'Needs a fielded system to tune against. Adds the Level 3 maturity outcomes, such as deception, breach and attack simulation, and RASP.',
    5: 'Needs the authorized system. Builds the activities SABER 2.0 added after the ATO decision that KESTREL had not already performed, two months ahead of ATO-2030 ending, so the SCA can assess them before reauthorization.',
}
for p, (name, start, end, fund) in PHASES.items():
    major = ', '.join(f'{c} ({phase_fa[p][c]})' for c in codes if phase_fa[p][c])
    ph.append(f'| Phase {p}, {name} | {start} to {end} | {RATIONALE[p]} | {fund} | '
              f'{act_count[p]} activities. {phase_count[p]} records start here: {major} |')
COLS = ['Not Started', 'In Progress', 'Blocked', 'Delivered']
status = ['| Pillar | Focus Area | Records | Activities | ' + ' | '.join(COLS) + ' |', '|---|---|---|---|' + '---|' * len(COLS)]
for pillar, fa, code, out, n, acts in stats:
    status.append(f'| {pillar} | [{fa}]({out}) | {n} | {acts} | ' + ' | '.join(str(state[code][c]) for c in COLS) + ' |')
status.append(f"| | **Total** | **{sum(s[4] for s in stats)}** | **{sum(s[5] for s in stats)}** | "
              + ' | '.join(f'**{sum(state[c][k] for c in state)}**' for k in COLS) + ' |')
c6 = ['| Contract | Selected Product / Service | Required Contract Clause(s) | Source | Status | Records |', '|---|---|---|---|---|---|']
for cid, (veh, clauses, srcx, st) in CONTRACTS.items():
    c6.append(f'| {cid} | {veh} | {clauses} | {srcx} | {st} | {len(contract_use[cid])} |')
gf = sorted({PRODUCTS[k][0] for k in PRODUCTS if PRODUCTS[k][1] == GOV})
os_ = sorted({PRODUCTS[k][0] for k in PRODUCTS if PRODUCTS[k][1] == OSS}, key=str.lower)
sa = sorted({PRODUCTS[k][0] for k in PRODUCTS if PRODUCTS[k][1] == SRC}, key=str.lower)
src = (src.replace('{{PHASES}}', '\n'.join(ph)).replace('{{STATUS}}', '\n'.join(status))
          .replace('{{CONTRACTS}}', '\n'.join(c6)).replace('{{GOV}}', ', '.join(gf))
          .replace('{{OSS}}', ', '.join(os_)).replace('{{SRC}}', ', '.join(sa)).replace('{{NREC}}', str(sum(s[4] for s in stats)))
          .replace('{{TAKEN}}', BOARD['taken']))
open(os.path.join(DOCS, 'index.md'), 'w', encoding='utf-8', newline='\n').write(src)
graph['phases'] = {p: {'name': v[0], 'start': v[1], 'end': v[2]} for p, v in PHASES.items()}
json.dump(graph, open(os.path.join(DOCS, 'dependencies.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
unused = [c for c in CONTRACTS if not contract_use[c]]
print(f"{sum(phase_count.values())} records by starting phase: {dict(sorted(phase_count.items()))}")
print(f"activities by phase: {dict(sorted(act_count.items()))}")
print(f'{len(used_pins)} pins used')
if set(NA) - used_na:
    sys.exit(f'Not-applicable entries that match no in-scope activity: {sorted(set(NA) - used_na)}')
if set(PINS) - used_pins:
    sys.exit(f'Pins that match no in-scope activity: {sorted(set(PINS) - used_pins)}')
if unused:
    print('Contracts no record uses:', unused)

# Every dependency must start no later than the outcome that relies on it. A
# reference to a capability, such as AI-5, means every in-scope outcome in it. A reference
# to an activity, such as GV-5.7.4, means the dependent needs only that activity.
late, missing, uneven = [], [], []
for oid, refs in dep_refs.items():
    for r in refs:
        if r.count('.') == 2:
            if r not in act_phase:
                missing.append(f'{oid} -> {r}')
            elif act_phase[r] > starts[oid]:
                late.append(f'{oid} (Phase {starts[oid]}) depends on {r} (Phase {act_phase[r]})')
            continue
        targets = [r] if r in starts else [o for o in starts if o.startswith(r + '.')]
        if not targets:
            missing.append(f'{oid} -> {r}')
        late += [f'{oid} (Phase {starts[oid]}) depends on {t} (Phase {starts[t]})' for t in targets if starts[t] > starts[oid]]
        # A dependency can start in time yet finish its Level 1 work later. Reviewed focus
        # areas get a warning, so a reviewer can judge whether the dependent needs that part.
        if oid[:2] in STRICT:
            uneven += [f'{oid} (starts Phase {starts[oid]}) depends on {t}, whose Level 1 work runs to Phase {l1_last[t]}'
                       for t in targets if l1_last.get(t, 0) > starts[oid]]
for c, ids in inherited.items():
    if c in STRICT:
        sys.exit(f'{c} records still carry their capability tailoring: {ids}. Write their own in OUT or list them in SHARED.')
print('Records still carrying capability tailoring, by unreviewed focus area: ' + ', '.join(f'{c} {len(v)}' for c, v in inherited.items()))
if missing:
    sys.exit('Dependencies on outcomes that are not in scope: ' + ', '.join(missing))
if late:
    sys.exit('Dependencies scheduled after the outcomes that rely on them:\n  ' + '\n  '.join(late))
print(f'{sum(len(v) for v in dep_refs.values())} dependency references, all scheduled in order')
if uneven:
    print(f'Warning, {len(uneven)} dependencies in reviewed focus areas finish their Level 1 work after the dependent starts:\n  '
          + '\n  '.join(uneven))
