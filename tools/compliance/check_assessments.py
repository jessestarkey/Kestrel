"""Check KESTREL's control assessment calendar, and report on it. CO-2.2.1 to CO-2.2.3.

The rules, from Section 2 of the Compliance Program Plan:
  (1) Every control KESTREL implements in whole or in part sits in exactly one yearly tier
      by its family, and every inherited control in the inherited tier. A quarterly tier
      names only controls KESTREL implements. CO-2.2.1.
  (2) Every tier takes its frequency from a row of the Continuous Monitoring Plan's
      assessment table, and every row there has a tier, so no frequency is chosen here.
  (3) The ATO assessment is due before the ATO decision, and the three-year cycle starts
      after it, so every control is assessed at least once in three years.
  (4) Every tier names an assessor whose reporting line is recorded. A tier assessed by
      someone not independent names an independent tier that covers the same controls,
      and no independent assessor reports inside the program. CO-2.2.2.
  (5) Every provider KESTREL inherits from by authorization is accepted with the AO's
      acceptance, is current in the provider register, and was checked within the last
      quarter. The acceptance terms are the plan's. CO-2.2.2.
  (6) Every record names a scheduled cycle and a known status. A cycle open on the clock
      has an assigned assessor. A delivered cycle names its determination date, and a
      cycle late by more than the slip threshold names its report to the AO. CO-2.2.3.
  (7) Section 2's calendar table is what this file writes, and so is the plan table on the
      Security Assessment Plan page.
  (8) Each Security Assessment Plan is written by an independent assessor and delivered,
      reviewed by the ISSM and the PMO ISSE, and approved by the AO on the assessor's
      recommendation, in that order and before any fieldwork it governs. RK-1.5.2.
  (9) A plan covers the five environments the design names, the fleet only through spares
      and the simulator, uses the NIST SP 800-53A procedures with all three methods, writes
      local procedures only for controls KESTREL implements, and names a team that reports
      to the AO with a lead assessor. Its phases fill the ATO window. RK-1.5.1.
  (10) The scope the reviewers recorded is the SCTM's scope today. When the SCTM's scope
      changes, the plan is revised and the scope recorded again for that revision. Until the
      revision is approved, a requested one that names the exact change holds the difference,
      up to the date the AO's answer is due. RK-1.5.3.
  (11) A plan is re-approved within twelve months of its last approval. Each revision names
      a known trigger and its record and is approved by the AO. Every cycle opening within
      the look-ahead is governed by a plan approved before it opens. RK-1.5.3.

A date still reading DATE-PENDING counts as the demo clock until the coordinator records it.
Run from the repository root:
    python tools/compliance/check_assessments.py [assessments.yaml]
    python tools/compliance/check_assessments.py --write     # rewrite Section 2's calendar and the plan page's table
    python tools/compliance/check_assessments.py --report    # the quarterly completion report
    python tools/compliance/check_assessments.py --record-scope PLAN-OR-REVISION DATE   # record the SCTM's scope at a review
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
PLAN = os.path.join(WIKI, 'Compliance-Program-Plan.md')
START, END = '<!-- assessment-calendar:start -->', '<!-- assessment-calendar:end -->'
SAP_PAGE = os.path.join(WIKI, 'Security-Assessment-Plan.md')
SCOPE = os.path.join(HERE, 'sap-scope.yaml')
P_START, P_END = '<!-- assessment-plan:start -->', '<!-- assessment-plan:end -->'
ENVIRONMENTS = ('cloud', 'data-center', 'alternate-site', 'fleet', 'ai-models')
METHODS = {'examine', 'interview', 'test'}
IMPLEMENTED = ('System-Specific', 'Hybrid')
STATUSES = ('assigned', 'in-progress', 'delivered')
# A provider is checked each quarter, and the check's window closes a week after the quarter.
VERIFY_DAYS = 100


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def sctm_rows(text):
    """Control ID to SCTM designation, splitting only on unescaped pipes."""
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in re.split(r'(?<!\\)\|', line)]
        if len(cells) > 4 and re.fullmatch(r'[A-Z]{2}-\d+(\(\d+\))?', cells[1]):
            out[cells[1]] = cells[3]
    return out


def conmon_rows(text):
    """The assessment table in Section 2 of the Continuous Monitoring Plan: family cell to frequency."""
    sec = text.split('**Assessment frequencies.**', 1)[-1].split('\n## ', 1)[0]
    out = {}
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if line.startswith('|') and len(cells) == 3 and cells[0] not in ('Control Family',) and not set(cells[0]) <= set('-'):
            out[cells[0]] = cells[1]
    return out


def load_sources():
    return dict(
        sctm=sctm_rows(open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()),
        conmon=conmon_rows(open(os.path.join(WIKI, 'Continuous-Monitoring-Plan.md'), encoding='utf-8').read()),
        providers=yaml.safe_load(open(os.path.join(ROOT, 'tools', 'inherited', 'providers.yaml'), encoding='utf-8'))['providers'],
        plan=open(PLAN, encoding='utf-8', newline='').read(),
        sap_page=open(SAP_PAGE, encoding='utf-8', newline='').read() if os.path.exists(SAP_PAGE) else '',
        scope=yaml.safe_load(open(SCOPE, encoding='utf-8')) if os.path.exists(SCOPE) else {},
        triggers={t['id'] for t in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'authorization', 'triggers.yaml'), encoding='utf-8'))['criteria']},
        clock=datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))


def add_years(d, n):
    return d.replace(year=d.year + n)


def calendar(reg, sctm):
    """Every dated cycle: id, tier, opens, due, assessor, and the controls it covers."""
    c = reg['cycles']
    start = c['first_cycle_starts'] if isinstance(c['first_cycle_starts'], datetime.date) else datetime.date.fromisoformat(str(c['first_cycle_starts']))
    implemented = sorted(k for k, v in sctm.items() if v in IMPLEMENTED)
    out = [dict(id='ato-2029', tier='ato', opens=c['ato_assessment']['opens'], due=c['ato_assessment']['due'],
                assessor=c['ato_assessment']['assessor'], controls=implemented)]
    for t in reg['tiers']:
        if t['kind'] == 'yearly':
            opens = add_years(start, t['year'] - 1)
            controls = [k for k in implemented if k[:2] in t['families']]
            out.append(dict(id=f"{t['id']}-{opens.year}", tier=t['id'], opens=opens, due=add_years(opens, 1) - datetime.timedelta(days=1),
                            assessor=t['assessor'], controls=controls))
        elif t['kind'] == 'quarterly':
            q = start
            for _ in range(4 * c['years']):
                nxt = datetime.date(q.year + (q.month > 9), (q.month + 2) % 12 + 1, 1)
                out.append(dict(id=f"{t['id']}-{q.year}-Q{(q.month - 1) // 3 + 1}", tier=t['id'], opens=q, due=nxt - datetime.timedelta(days=1),
                                assessor=t['assessor'], controls=list(t['controls'])))
                q = nxt
    return out


def check(reg, src):
    errors, clock, sctm = [], src['clock'], src['sctm']
    tiers = {t.get('id'): t for t in reg.get('tiers') or []}
    assessors = reg.get('assessors') or {}
    # (1) Tiers cover the SCTM.
    for ctl, des in sctm.items():
        if des in IMPLEMENTED:
            homes = [t['id'] for t in tiers.values() if t.get('kind') == 'yearly' and ctl[:2] in (t.get('families') or [])]
            if len(homes) != 1:
                errors.append(f'(1) {ctl} sits in {len(homes)} yearly tiers, not one')
    if not any(t.get('kind') == 'inherited' for t in tiers.values()) and any(v == 'Inherited' for v in sctm.values()):
        errors.append('(1) the SCTM holds inherited controls, and no tier takes them')
    for t in tiers.values():
        for ctl in t.get('controls') or []:
            if sctm.get(ctl) not in IMPLEMENTED:
                errors.append(f"(1) {t['id']} names {ctl}, which KESTREL does not implement in the SCTM")
    # (2) Frequencies come from the Continuous Monitoring Plan.
    rows = src['conmon']
    for t in tiers.values():
        f = rows.get(t.get('conmon_row'))
        if f is None:
            errors.append(f"(2) {t.get('id')} uses {t.get('conmon_row')!r}, which is not a row of the Continuous Monitoring Plan's assessment table")
        elif (t['kind'] == 'quarterly' and not f.startswith('Every quarter')) or (t['kind'] == 'yearly' and f != f"Year {t.get('year')} of each cycle") \
                or (t['kind'] == 'inherited' and 'provider' not in f):
            errors.append(f"(2) {t['id']} is a {t['kind']} tier, but its row's frequency is {f!r}")
    for row in rows:
        if not any(t.get('conmon_row') == row for t in tiers.values()):
            errors.append(f'(2) the Continuous Monitoring Plan row {row!r} has no tier')
    # (3) The cycle dates.
    c = reg.get('cycles') or {}
    ato = day(c.get('ato_decision'), clock)
    if day(c['ato_assessment']['due'], clock) >= ato or day(c['first_cycle_starts'], clock) <= ato or c.get('years') != 3:
        errors.append('(3) the ATO assessment must be due before the ATO decision, and a three-year cycle must start after it')
    # (4) Assessors and independence.
    for t in tiers.values():
        a = assessors.get(t.get('assessor'))
        if not a or not a.get('reports_to') or not a.get('why'):
            errors.append(f"(4) {t.get('id')} names assessor {t.get('assessor')}, whose reporting line is not recorded")
            continue
        if not a.get('independent'):
            cover = tiers.get(t.get('independent_cover'))
            if not cover or not (assessors.get(cover.get('assessor')) or {}).get('independent') \
                    or any(ctl[:2] not in (cover.get('families') or []) for ctl in t.get('controls') or []):
                errors.append(f"(4) {t['id']} is assessed by someone not independent, and names no independent tier covering its controls")
    for k, a in assessors.items():
        if a.get('independent') and re.search(r'\b(ISSM|program manager|PMO ISSE)\b', str(a.get('reports_to'))):
            errors.append(f'(4) {k} is recorded as independent but reports inside the program')
    # (5) Accepted external assessments.
    s2 = src['plan'].replace('\r\n', '\n').split('## 2.', 1)[-1].split('\n## 3.', 1)[0]
    for term in reg.get('acceptance_terms') or []:
        if term not in s2:
            errors.append(f'(5) the acceptance term {term!r} is not in Section 2 of the plan')
    lev = {x.get('provider'): x for x in reg.get('leveraged') or []}
    for pid, p in src['providers'].items():
        if p.get('kind') != 'policy' and pid not in lev:
            errors.append(f'(5) KESTREL inherits from {pid} by authorization, and its assessment is not accepted')
    for pid, x in lev.items():
        p = src['providers'].get(pid)
        if not p or not x.get('accepted_by') or 'AO' not in x['accepted_by']:
            errors.append(f'(5) {pid} is accepted without being in the provider register or without the AO\'s acceptance')
        elif p.get('status') != 'current' or (clock - day(p['last_verified'], clock)).days > VERIFY_DAYS \
                or (p.get('expires') and day(p['expires'], clock) < clock):
            errors.append(f'(5) {pid} is accepted, but its authorization is not current or was not checked within the last quarter')
    # (6) Records.
    cal = {x['id']: x for x in calendar(reg, sctm)}
    recs = {r.get('cycle'): r for r in reg.get('records') or []}
    for cid, r in recs.items():
        if cid not in cal or r.get('status') not in STATUSES or r.get('assessor') not in assessors or not r.get('assigned'):
            errors.append(f'(6) record {cid} names no scheduled cycle, a known status, an assessor, and an assigned date')
            continue
        if day(r['assigned'], clock) > clock:
            errors.append(f'(6) record {cid} was assigned after the clock')
        if r['status'] == 'delivered' and not r.get('determination'):
            errors.append(f'(6) record {cid} is delivered with no determination date')
        due = day(cal[cid]['due'], clock)
        done = day(r['determination'], clock) if r.get('determination') else clock
        if (done - due).days > reg.get('slip_report_days', 30) and not r.get('reported_to_ao'):
            errors.append(f'(6) cycle {cid} slipped more than {reg.get("slip_report_days", 30)} days with no report to the AO')
    for cid, x in cal.items():
        if day(x['opens'], clock) <= clock and cid not in recs:
            errors.append(f'(6) cycle {cid} opened on {x["opens"]} with no assigned assessor')
    return errors + check_plans(reg, src)


def scope_now(sctm):
    """The SCTM's assessment scope: the controls KESTREL implements, and those it inherits."""
    return {'implemented': sorted(k for k, v in sctm.items() if v in IMPLEMENTED),
            'inherited': sorted(k for k, v in sctm.items() if v == 'Inherited')}


def last_approval(p, clock):
    """The plan's latest approval: its own, or its latest approved revision's, with the record it belongs to."""
    out = (p['id'], day(p['approval']['date'], clock), day(p['review']['date'], clock))
    for r in p.get('revisions') or []:
        if (r.get('approved') or {}).get('date'):
            out = (r['id'], day(r['approved']['date'], clock), day(r['date'], clock))
    return out


def governed(p, cycle, clock):
    """True when plan p governs the calendar cycle: named, or opening before its re-approval date."""
    if cycle['id'] in (p.get('governs') or []):
        return True
    return day(p['approval']['date'], clock) <= day(cycle['opens'], clock) < day(p['reapproval_due'], clock)


def check_plans(reg, src):
    errors, clock, sctm = [], src['clock'], src['sctm']
    assessors = reg.get('assessors') or {}
    impl = set(scope_now(sctm)['implemented'])
    cal = calendar(reg, sctm)
    rev = reg.get('plan_revision') or {}
    plans = reg.get('plans') or []
    if not plans:
        return ['(8) no Security Assessment Plan is recorded']
    ids = [p.get('id') for p in plans]
    if len(set(ids)) != len(ids):
        errors.append('(8) plan IDs must be unique')
    for p in plans:
        pid = p.get('id', '?')
        if not re.fullmatch(r'SAP-\d{4}-\d{2}', str(pid)):
            errors.append(f'(8) {pid} is not a SAP-year-number ID')
        # (8) Authorship, review, and approval, in order.
        a = assessors.get(p.get('authored_by')) or {}
        if not a.get('independent'):
            errors.append(f'(8) {pid} is not written by an independent assessor')
        if not p.get('delivery') or not os.path.exists(os.path.join(ROOT, p['delivery'])):
            errors.append(f'(8) {pid}: the delivery record is not on file')
        rv, ap = p.get('review') or {}, p.get('approval') or {}
        if not any('ISSM' in b for b in rv.get('by') or []) or not any('PMO ISSE' in b for b in rv.get('by') or []):
            errors.append(f'(8) {pid}: the ISSM and the PMO ISSE review its scope')
        if 'AO' not in str(ap.get('by')) or ap.get('recommended_by') != p.get('authored_by'):
            errors.append(f"(8) {pid}: the AO approves it on its author's recommendation")
        try:
            delivered, reviewed, approved = (day(x, clock) for x in (p['delivered'], rv['date'], ap['date']))
        except (KeyError, TypeError, ValueError):
            errors.append(f'(8) {pid}: names its delivery, review, and approval dates')
            continue
        if not delivered <= reviewed <= approved <= clock:
            errors.append(f'(8) {pid}: delivered, reviewed, and approved in that order, none after the clock')
        phases = p.get('phases') or []
        firsts = [day(x['opens'], clock) for x in phases]
        for c in cal:
            if governed(p, c, clock) and approved >= day(c['opens'], clock):
                errors.append(f"(8) {pid} is approved on {approved}, not before cycle {c['id']} opens")
        if firsts and approved >= min(firsts):
            errors.append(f'(8) {pid} is approved on {approved}, not before its fieldwork opens')
        # (9) Content.
        sc = p.get('scope') or {}
        env = sc.get('environments') or {}
        for e in ENVIRONMENTS:
            if not env.get(e):
                errors.append(f'(9) {pid} does not cover the {e} environment')
        if env.get('fleet') and not ('spare' in env['fleet'] and 'simulator' in env['fleet']):
            errors.append(f'(9) {pid} reaches the fleet only through spares and the simulator')
        if not sc.get('inherited') or 'package' not in sc['inherited']:
            errors.append(f"(9) {pid} assesses inherited controls through each provider's package")
        pr = p.get('procedures') or {}
        if '800-53A' not in str(pr.get('catalog')) or set(pr.get('methods') or []) != METHODS:
            errors.append(f'(9) {pid} uses NIST SP 800-53A with examine, interview, and test')
        for ctl in pr.get('local') or []:
            if ctl not in impl:
                errors.append(f'(9) {pid} writes a local procedure for {ctl}, which KESTREL does not implement')
        tm = p.get('team') or {}
        if 'AO' not in str(tm.get('reports_to')) or not any(r.get('role') == 'Lead assessor' for r in tm.get('roles') or []) \
                or any(not r.get('covers') for r in tm.get('roles') or []):
            errors.append(f'(9) {pid} names a team that reports to the AO, a lead assessor, and what each role covers')
        if p.get('governs') and 'ato-2029' in p['governs']:
            ato = reg['cycles']['ato_assessment']
            spans = sorted((day(x['opens'], clock), day(x['ends'], clock)) for x in phases)
            if not spans or spans[0][0] != day(ato['opens'], clock) or spans[-1][1] != day(ato['due'], clock) \
                    or any(b[0] != a[1] + datetime.timedelta(days=1) for a, b in zip(spans, spans[1:])):
                errors.append(f'(9) {pid}: its phases fill the ATO window from {ato["opens"]} to {ato["due"]} without a gap')
        # (11) Revisions and re-approval.
        for r in p.get('revisions') or []:
            t, ra = r.get('trigger'), r.get('approved') or {}
            if r.get('requested') and not ra.get('date'):
                if t not in (rev.get('triggers') or {}) or not r.get('ref'):
                    errors.append(f"(11) {pid} revision {r.get('id')} names no known trigger and record")
                continue
            if t not in (rev.get('triggers') or {}) and t != 'annual':
                errors.append(f"(11) {pid} revision {r.get('id')} names no known trigger")
            elif t == 'material-change' and r.get('ref') not in src['triggers']:
                errors.append(f"(11) {pid} revision {r.get('id')} names no reauthorization trigger")
            elif not r.get('ref') and t != 'annual':
                errors.append(f"(11) {pid} revision {r.get('id')} names no record behind its trigger")
            if 'AO' not in str(ra.get('by')) or not ra.get('date') or day(ra['date'], clock) < day(r.get('date'), clock):
                errors.append(f"(11) {pid} revision {r.get('id')} is approved again by the AO, on or after its date")
        rec, when, _ = last_approval(p, clock)
        if day(p['reapproval_due'], clock) > add_years(when, 1):
            errors.append(f'(11) {pid} is re-approved more than twelve months after {when}')
        if day(p['reapproval_due'], clock) < clock:
            errors.append(f"(11) {pid} passed its re-approval date {p['reapproval_due']}")
    # (10) The recorded scope is today's SCTM scope, for the latest approved record.
    s = src.get('scope') or {}
    now = scope_now(sctm)
    latest = max(plans, key=lambda p: last_approval(p, clock)[1])
    rec, _, reviewed = last_approval(latest, clock)
    pending = [r for p in plans for r in p.get('revisions') or []
               if r.get('requested') and not (r.get('approved') or {}).get('date')]
    for r in pending:
        if day(r['requested']['ao_due'], clock) < clock:
            errors.append(f"(10) revision {r['id']} passed {r['requested']['ao_due']} with no approval by the AO")
    held = {'implemented': (set(), set()), 'inherited': (set(), set())}
    for r in pending:
        ch = r.get('scope_change') or {}
        held['implemented'][0].update(ch.get('implemented_add') or []); held['implemented'][1].update(ch.get('implemented_drop') or [])
        held['inherited'][0].update(ch.get('inherited_add') or []); held['inherited'][1].update(ch.get('inherited_drop') or [])
    for k in ('implemented', 'inherited'):
        got = (set(s.get(k) or []) | held[k][0]) - held[k][1]
        if got != set(now[k]):
            add, drop = sorted(set(now[k]) - got), sorted(got - set(now[k]))
            errors.append(f'(10) the SCTM\'s {k} scope changed since {s.get("for")} was reviewed, adding {add or "none"} and dropping {drop or "none"}. '
                          'Revise the plan under RK-1.5.3, then run check_assessments.py --record-scope')
    if s.get('for') != rec or day(s.get('recorded'), clock) != reviewed:
        errors.append(f'(10) sap-scope.yaml must record the scope reviewed for {rec} on {reviewed}')
    # (11) Every cycle opening within the look-ahead is governed by an approved plan.
    horizon = clock + datetime.timedelta(days=rev.get('lookahead_days', 90))
    for c in cal:
        if day(c['opens'], clock) <= horizon and not any(governed(p, c, clock) for p in plans):
            errors.append(f"(11) cycle {c['id']} opens on {c['opens']} with no approved plan governing it")
    return errors


def render_plan(reg, src):
    clock = src['clock']
    now = scope_now(src['sctm'])
    names = {k: a['name'].split(',')[0] for k, a in reg['assessors'].items()}
    lines = [P_START, '| Plan | Author | Delivered | Reviewed | Approved by the AO | Re-approval due | Governs |', '|---|---|---|---|---|---|---|']
    for p in reg['plans']:
        cyc = [c['id'] for c in calendar(reg, src['sctm']) if governed(p, c, clock)]
        lines.append(f"| {p['id']} | {names[p['authored_by']]} | {p['delivered']} | {p['review']['date']} | {p['approval']['date']} | "
                     f"{p['reapproval_due']} | {', '.join(x for x in cyc if x in (p.get('governs') or []))}, and {len(cyc) - len(p.get('governs') or [])} calendar cycles opening before re-approval |")
    p = reg['plans'][-1]
    lines += ['', '| Phase | Opens | Ends |', '|---|---|---|'] + [f"| {x['name'].capitalize()} | {x['opens']} | {x['ends']} |" for x in p['phases']]
    lines += ['', f"The recorded scope holds {len(now['implemented'])} controls KESTREL implements in whole or in part and "
              f"{len(now['inherited'])} inherited controls, as the SCTM shows them today. "
              f"Local procedures cover {' and '.join(p['procedures']['local'])}, which the CCSD's tailoring adds."]
    for r in p.get('revisions') or []:
        if r.get('requested') and not (r.get('approved') or {}).get('date'):
            q = r['requested']
            lines += ['', f"Revision {r['id']} was requested on {q['date']}, with the SCA's delivery due {q['sca_due']} and the AO's answer due {q['ao_due']}. "
                      f"{r['summary']} Until it is approved, the recorded scope above includes the change it names."]
    lines += [P_END]
    return '\n'.join(lines)


def render(reg, src):
    tiers = reg['tiers']
    cal = calendar(reg, src['sctm'])
    names = {k: a['name'].split(',')[0] for k, a in reg['assessors'].items()}
    lines = [START, '| Tier | Controls | Frequency, from the Continuous Monitoring Plan | Assessor | First due |', '|---|---|---|---|---|']
    for t in tiers:
        first = next((x['due'] for x in cal if x['tier'] == t['id']), None)
        if t['kind'] == 'quarterly':
            what = ', '.join(t['controls'])
        elif t['kind'] == 'yearly':
            what = f"{len(next(x['controls'] for x in cal if x['tier'] == t['id']))} controls in {', '.join(t['families'])}"
        else:
            what = f"{sum(v == 'Inherited' for v in src['sctm'].values())} inherited controls"
        who = names[t['assessor']] + (', with the SCA in Year 2' if t.get('independent_cover') else '')
        lines.append(f"| {t['id']} | {what} | {src['conmon'][t['conmon_row']]} | {who} | {first or 'When each provider renews'} |")
    ato = cal[0]
    lines += ['', '| Cycle | Opens | Due | Assessor | Scope |', '|---|---|---|---|---|',
              f"| {ato['id']} | {ato['opens']} | {ato['due']} | {names[ato['assessor']]} | All {len(ato['controls'])} controls KESTREL implements, for the ATO |"]
    for x in cal[1:]:
        if x['tier'].startswith('year'):
            lines.append(f"| {x['id']} | {x['opens']} | {x['due']} | {names[x['assessor']]} | {len(x['controls'])} controls |")
    q = [x for x in cal if x['tier'].startswith('quarterly')]
    lines += ['', f"The three quarterly tiers each run {len(q) // 3} cycles, due on the last day of each quarter from {min(x['due'] for x in q)} to {max(x['due'] for x in q)}. "
              'The inherited tier follows each provider\'s own renewal, which the provider authorization status check confirms each quarter.', END]
    return '\n'.join(lines)


def report(reg, src):
    clock, cal = src['clock'], calendar(reg, src['sctm'])
    recs = {r['cycle']: r for r in reg.get('records') or []}
    rows = {'delivered': [], 'in progress': [], 'assigned': [], 'slipped': [], 'not started': []}
    for x in cal:
        r = recs.get(x['id'])
        due = day(x['due'], clock)
        if r and r['status'] == 'delivered':
            rows['delivered'].append(x['id'])
        elif due < clock:
            rows['slipped'].append(x['id'])
        elif r:
            rows[r['status'].replace('-', ' ')].append(x['id'])
        elif day(x['opens'], clock) <= clock:
            rows['not started'].append(x['id'])
    last = {}
    for x in cal:
        r = recs.get(x['id'])
        if r and r['status'] == 'delivered':
            for ctl in x['controls']:
                last[ctl] = max(last.get(ctl, datetime.date.min), day(r['determination'], clock))
    aged = sorted({ctl for x in cal if day(x['due'], clock) < clock for ctl in x['controls'] if last.get(ctl, datetime.date.min) < day(x['opens'], clock)})
    print(f'Assessment completion as of {clock}: {len(cal)} scheduled cycles')
    for k, v in rows.items():
        print(f"  {k}: {len(v)}{' (' + ', '.join(v) + ')' if v else ''}")
    print(f"  controls unassessed past their tier's interval: {len(aged)}{' (' + ', '.join(aged) + ')' if aged else ''}")
    soon = [f"{pid} on {p['expires']}" for pid, p in src['providers'].items()
            if p.get('expires') and 0 <= (day(p['expires'], clock) - clock).days <= 180]
    print(f"  accepted provider authorizations renewing within 180 days: {', '.join(soon) or 'none'}")


if __name__ == '__main__':
    argv = sys.argv[1:]
    path = next((a for a in argv if a.endswith('.yaml')), os.path.join(HERE, 'assessments.yaml'))
    reg = yaml.safe_load(open(path, encoding='utf-8'))
    src = load_sources()
    if '--report' in argv:
        report(reg, src)
        sys.exit(0)
    if '--record-scope' in argv:
        # RK-1.5.2 and RK-1.5.3. Record the SCTM's scope as the reviewers saw it.
        i = argv.index('--record-scope')
        rec, when = argv[i + 1], argv[i + 2]
        now = scope_now(src['sctm'])
        body = ('# The SCTM scope the ISSM and the PMO ISSE reviewed for a Security Assessment Plan or its\n'
                '# revision. Written by check_assessments.py --record-scope, never by hand. RK-1.5.2.\n'
                f'for: {rec}\nrecorded: {when}\n'
                + ''.join(f'{k}: [{", ".join(v)}]\n' for k, v in now.items()))
        open(SCOPE, 'w', encoding='utf-8', newline='').write(body.replace('\n', '\r\n'))
        print(f"Recorded {len(now['implemented'])} implemented and {len(now['inherited'])} inherited controls for {rec}")
        sys.exit(0)
    errors = check(reg, src)
    block = render(reg, src)
    crlf = '\r\n' in src['plan']
    plan = src['plan'].replace('\r\n', '\n')
    if START not in plan or END not in plan:
        errors.append('(7) Section 2 of the Compliance Program Plan has no calendar markers')
    elif '--write' in argv:
        new = plan.split(START, 1)[0] + block + plan.split(END, 1)[1]
        open(PLAN, 'w', encoding='utf-8', newline='').write(new.replace('\n', '\r\n') if crlf else new)
    elif START + plan.split(START, 1)[1].split(END, 1)[0] + END != block:
        errors.append('(7) the calendar in Section 2 is out of date; run python tools/compliance/check_assessments.py --write')
    page = src['sap_page'].replace('\r\n', '\n')
    pblock = render_plan(reg, src)
    if P_START not in page or P_END not in page:
        errors.append('(7) the Security Assessment Plan page has no plan markers')
    elif '--write' in argv:
        new = page.split(P_START, 1)[0] + pblock + page.split(P_END, 1)[1]
        open(SAP_PAGE, 'w', encoding='utf-8', newline='').write(new.replace('\n', '\r\n'))
    elif P_START + page.split(P_START, 1)[1].split(P_END, 1)[0] + P_END != pblock:
        errors.append('(7) the plan table on the Security Assessment Plan page is out of date; run python tools/compliance/check_assessments.py --write')
    if errors:
        sys.exit('Control assessment calendar check failed:\n  ' + '\n  '.join(errors))
    print(f"Control assessment calendar: {len(reg['tiers'])} tiers over {sum(v in IMPLEMENTED for v in src['sctm'].values())} implemented and "
          f"{sum(v == 'Inherited' for v in src['sctm'].values())} inherited controls, {len(calendar(reg, src['sctm']))} dated cycles, "
          f"{len(reg['leveraged'])} accepted providers, "
          f"{len(reg['plans'])} assessment plan, re-approval due {reg['plans'][-1]['reapproval_due']}")
