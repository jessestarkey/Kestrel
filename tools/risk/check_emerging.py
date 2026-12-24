"""Check KESTREL's emerging technology risk assessments and their register entries.
RK-1.9.1 to RK-1.9.3, under Section 7 of the Risk Management Program Charter.

The rules:
  (1) The process names its trigger, who assesses, the scoring, the material ratings,
      the environments, the decisions, and the routes.
  (2) Every assessment has a unique ETA-year-number ID, the technology, who proposed it,
      the decision it serves, who assessed it, and an ISO date or DATE-PENDING.
  (3) Every exposure is scored on Section 1's scales and rated as Section 1 bands it,
      names controls in the SCTM, and is covered or a gap. A covered exposure names what
      covers it, and a gap names the design answer needed before fielding.
  (4) An AI or ML technology is handed to the AI/ML Use Case Inventory with a use case
      that exists, and to the AI/ML Vendor/Model Risk Assessment with a supplier that
      exists or new. Any other technology is handed to the Security Impact Analysis.
      Every excluded environment is one the process lists, with its reason.
  (5) Every material exposure, rated Moderate or above or left as a gap, names a register
      entry. That entry comes through the emerging-technology route with this exposure as
      its source, carries the same score, and lists every control the exposure names.
      Every register entry on that route traces to an exposure here.
  (6) The decision is one the process lists. A decided technology names who decided and
      when. A deferred or declined one gives its reason, and its register entries are
      closed rather than removed. An adopted or pending one keeps its gap entries open.
  (7) The watch list (RK-1.9.1) is refreshed every six months by a named owner, from the
      sources it lists, over a horizon in years. Its next refresh is due by the end of
      the half-year after the last, and has not passed. Every entry has a unique ETW-number ID, a class and
      a source the list names, and why it could reach KESTREL. An assessed entry names an
      assessment here, a dropped one gives its reason, and every assessment traces to
      exactly one assessed entry.

Run from the repository root: python tools/risk/check_emerging.py [emerging.yaml]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')


def band(score):
    """Section 1's rating for a likelihood times impact score, as check_register.py gives it."""
    return 'Very Low' if score <= 3 else 'Low' if score <= 6 else 'Moderate' if score <= 12 else 'High' if score <= 16 else 'Very High'


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def sources(path=None):
    deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
    return dict(emerging=yaml.safe_load(open(path or os.path.join(HERE, 'emerging.yaml'), encoding='utf-8')),
                register=y('tools', 'risk', 'register.yaml'),
                use_cases={u['id'] for u in y('tools', 'ai', 'use-cases.yaml').get('use_cases') or []},
                suppliers={s['id'] for s in y('tools', 'ai', 'vendor-risk.yaml').get('suppliers') or []},
                outcomes={o['id'] for o in deps['outcomes']},
                sctm=set(re.findall(r'^\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| ', open(os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read(), re.M)))


def dated(v):
    return v == 'DATE-PENDING' or bool(DATE.fullmatch(str(v)))


def check(s):
    errors = []
    e = s['emerging']
    p = e.get('process') or {}
    # (1)
    for k in ('trigger', 'assessed_by', 'scoring', 'material', 'environments', 'decisions', 'routes'):
        if not p.get(k):
            errors.append(f'(1) the process names no {k}')
    for r in p.get('routes') or {}:
        if r not in s['outcomes']:
            errors.append(f'(1) the process routes to {r}, which is not an outcome in the SIP')
    material = set(p.get('material') or [])
    risks = {r['id']: r for r in s['register'].get('risks') or []}
    named, seen = set(), set()
    for a in e.get('assessments') or []:
        aid = a.get('id', '?')
        # (2)
        if not re.fullmatch(r'ETA-\d{4}-\d{3}', aid) or aid in seen:
            errors.append(f'(2) {aid}: IDs are ETA-year-number and unique')
        seen.add(aid)
        for k in ('technology', 'proposed_by', 'discussion', 'assessed_by'):
            if not a.get(k):
                errors.append(f'(2) {aid}: names no {k}')
        if not dated(a.get('assessed')):
            errors.append(f'(2) {aid}: the assessed date is an ISO date or DATE-PENDING')
        decision = a.get('decision')
        for x in a.get('exposures') or []:
            xid = f"{aid} {x.get('id')}"
            # (3)
            li, im = x.get('likelihood'), x.get('impact')
            if li not in range(1, 6) or im not in range(1, 6) or x.get('rating') != band(li * im):
                errors.append(f"(3) {xid}: {li} x {im} is rated {band(li * im) if isinstance(li, int) and isinstance(im, int) else 'nothing'} under Section 1")
            if not x.get('controls') or set(x['controls']) - s['sctm']:
                errors.append(f'(3) {xid}: names controls, each in the SCTM')
            cov = x.get('coverage')
            if cov == 'covered' and not x.get('covered_by'):
                errors.append(f'(3) {xid}: a covered exposure names what covers it')
            elif cov == 'gap' and not x.get('design_answer'):
                errors.append(f'(3) {xid}: a gap names the design answer needed before fielding')
            elif cov not in ('covered', 'gap'):
                errors.append(f'(3) {xid}: is covered or a gap')
            # (5)
            is_material = x.get('rating') in material or cov == 'gap'
            rid = x.get('risk')
            if is_material and not rid:
                errors.append(f'(5) {xid}: a material exposure names its register entry')
            if rid:
                r = risks.get(rid)
                named.add(rid)
                if not r:
                    errors.append(f'(5) {xid}: names {rid}, which is not in the register')
                    continue
                if r['source'].get('route') != 'emerging-technology' or r['source'].get('ref') != xid:
                    errors.append(f'(5) {xid}: {rid} must come through the emerging-technology route from {xid}')
                if (r.get('likelihood'), r.get('impact'), r.get('rating')) != (li, im, x.get('rating')):
                    errors.append(f'(5) {xid}: {rid} is scored differently from the exposure')
                if set(x.get('controls') or []) - set(r.get('controls') or []):
                    errors.append(f'(5) {xid}: {rid} does not list every control the exposure names')
                # (6)
                if decision in ('deferred', 'declined') and r.get('status') != 'closed':
                    errors.append(f'(6) {xid}: {aid} is {decision}, so {rid} is closed with its reasoning')
                if decision in ('pending', 'adopt-with-controls') and cov == 'gap' and r.get('status') == 'closed':
                    errors.append(f'(6) {xid}: {aid} is {decision}, so the gap entry {rid} stays open')
        # (4)
        to = [(r.get('to'), r.get('ref')) for r in a.get('routes') or []]
        if a.get('ai'):
            if not any(t == 'GV-4.1' and ref in s['use_cases'] for t, ref in to):
                errors.append(f'(4) {aid}: an AI technology goes to the AI/ML Use Case Inventory with a use case that exists')
            if not any(t == 'GV-4.6' and (ref in s['suppliers'] or ref == 'new') for t, ref in to):
                errors.append(f'(4) {aid}: an AI technology goes to the AI/ML Vendor/Model Risk Assessment with a supplier, or new')
        elif not any(t == 'GV-5.11' for t, _ in to):
            errors.append(f'(4) {aid}: a technology that changes the system goes to the Security Impact Analysis')
        for t, ref in to:
            if t not in (p.get('routes') or {}) or not ref:
                errors.append(f'(4) {aid}: routes to {t}, which the process does not name, or with no reference')
        for x in a.get('excluded_environments') or []:
            if x.get('environment') not in (p.get('environments') or []) or not x.get('why'):
                errors.append(f"(4) {aid}: excludes {x.get('environment')}, which must be an environment the process lists, with its reason")
        # (6)
        if decision not in (p.get('decisions') or []):
            errors.append(f'(6) {aid}: the decision {decision} is not one the process lists')
        elif decision != 'pending':
            if not a.get('decided_by') or not dated(a.get('decided')):
                errors.append(f'(6) {aid}: a decided technology names who decided and when')
            if decision in ('deferred', 'declined') and not a.get('reason'):
                errors.append(f'(6) {aid}: a {decision} technology gives its reason')
    # (5) Every register entry on the route traces here.
    for rid, r in risks.items():
        if r['source'].get('route') == 'emerging-technology' and rid not in named:
            errors.append(f'(5) {rid}: comes through the emerging-technology route but no assessed exposure names it')
    errors += check_watch(e, seen)
    return errors


def check_watch(e, assessed_ids):
    """(7) The watch list."""
    errors = []
    w = e.get('watch') or {}
    clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
    if w.get('cadence') != 'Periodic (Semi-Annual)' or not w.get('owner') or not isinstance(w.get('horizon_years'), int):
        errors.append('(7) the watch list is refreshed every six months by a named owner over a horizon in years')
    if not w.get('classes') or not w.get('sources'):
        errors.append('(7) the watch list names its technology classes and its sources')
    if not dated(w.get('refreshed')) or not dated(w.get('next_due')) or w.get('next_due') == 'DATE-PENDING':
        errors.append('(7) the watch list gives the date it was refreshed and the date the next refresh is due')
    else:
        last = clock if w['refreshed'] == 'DATE-PENDING' else datetime.date.fromisoformat(str(w['refreshed']))
        nxt = datetime.date.fromisoformat(str(w['next_due']))
        # The next refresh falls by the end of the half-year after the one refreshed in.
        limit = datetime.date(last.year, 12, 31) if last.month <= 6 else datetime.date(last.year + 1, 6, 30)
        if last > clock or nxt > limit or nxt < clock:
            errors.append(f"(7) the refresh on {w['refreshed']} sets the next for {w['next_due']}, which must fall by {limit} and not have passed")
    seen, traced = set(), {}
    for x in w.get('entries') or []:
        wid = x.get('id', '?')
        if not re.fullmatch(r'ETW-\d{3}', wid) or wid in seen:
            errors.append(f'(7) {wid}: IDs are ETW-number and unique')
        seen.add(wid)
        if not x.get('technology') or not x.get('why'):
            errors.append(f'(7) {wid}: names the technology and why it could reach KESTREL')
        if x.get('class') not in (w.get('classes') or []) or x.get('source') not in (w.get('sources') or []):
            errors.append(f"(7) {wid}: its class {x.get('class')} and source {x.get('source')} must be ones the list names")
        st = x.get('status')
        if st == 'assessed':
            if x.get('assessment') not in assessed_ids:
                errors.append(f"(7) {wid}: is assessed, but names {x.get('assessment')}, which is not an assessment here")
            traced.setdefault(x.get('assessment'), []).append(wid)
        elif st == 'dropped':
            if not x.get('reason'):
                errors.append(f'(7) {wid}: a dropped entry gives its reason')
        elif st != 'watching':
            errors.append(f'(7) {wid}: the status {st} is not watching, assessed, or dropped')
    for aid in sorted(assessed_ids):
        if len(traced.get(aid, [])) != 1:
            errors.append(f'(7) {aid}: traces to {len(traced.get(aid, []))} assessed watch-list entries, not one')
    return errors


if __name__ == '__main__':
    s = sources(sys.argv[1] if len(sys.argv) > 1 else None)
    errs = check(s)
    if errs:
        sys.exit('Emerging technology check failed:\n  ' + '\n  '.join(errs))
    a = s['emerging']['assessments']
    n = sum(1 for x in a for e in x['exposures'] if e.get('risk'))
    print(f'Emerging technology: {len(a)} assessments, {sum(len(x["exposures"]) for x in a)} exposures scored, '
          f'{n} material exposures entered in the risk register')
