"""Check KESTREL's assessment and audit register. CO-2.3.1 to CO-2.3.3, CO-3.1.1 to CO-3.1.4, and CO-3.2.1 to CO-3.2.3.

The rules, from Sections 3 to 5 of the Compliance Program Plan:
  (1) Every delivery is filed unchanged: each file exists and has the digest recorded
      when it came.
  (2) Every repository path a delivery cites exists, or the register names it with the
      response that answers it.
  (3) Every date the register records as done is on or before the demo clock, and every
      response went by its due date. A due date the register copies from a delivery is
      the delivery's own.
  (4) Every finding in a delivered report has a disposition, and every disposition is a
      finding the report holds. An existing or reopened route names open POA&M items, a
      reopened one with a correction dated on or after the finding was first reported, a
      new route names an item whose source names the finding. A Completed item counts
      only when an ISSO verified its closure on or after the finding was first reported,
      since the plan then ran to its end. A contested route
      names records that exist or are answered, with a dispute date. A closed route
      matches the outside party's own closure.
  (5) The Security Control Assessment's program-side approvals came before fieldwork opened,
      from the people the scope names, with the rules of engagement approved by the ISSM
      in office and recorded as the pentest register's engagement approval. CO-2.3.1.
  (6) The internal audit charter reports outside the program, the plan covers every
      registered document within its coverage years, each report's findings are the
      register's, a High finding reached the AO by its date with a record on file, and a
      finding past its due date has a POA&M item. CO-3.1.1 to CO-3.1.3.
  (7) An external audit names its body, authority, scope, accountable person, and
      coordinator, confirmed its points of contact by their date, ran a releasability
      review before each tranche went, and has an entry for every evidence request.
      CO-3.2.1 to CO-3.2.3.
  (8) Sections 3 to 5 of the Compliance Program Plan point here, and every record the
      register names is on file.

Run from the repository root: python tools/compliance/check_audits.py [audits.yaml]
"""
import datetime as dt, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import paths as EP  # noqa: E402
PATHS = re.compile(r'\b((?:evidence|tools|infra|docs|threat-models)/[\w./*-]*[\w*])')
ROUTES = ('existing', 'reopened', 'new', 'contested', 'closed')


def load(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def digest(path):
    return hashlib.sha256(open(os.path.join(ROOT, path), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()


def on_file(path):
    """Whether a path is on file, reading a delivery's pre-nesting evidence path in today's layout."""
    return bool(path) and os.path.exists(os.path.join(ROOT, EP.current(path)))


reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'audits.yaml'), encoding='utf-8'))
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
# The test points the check at an edited POA&M copy through the environment.
POAM = os.environ.get('AUDITS_POAM') or os.path.join(ROOT, 'tools', 'poam', 'poam.yaml')
poam = {i['id']: i for i in yaml.safe_load(open(POAM, encoding='utf-8'))['items']}
errors = []


def done(where, v):
    """A date the register records as done: a real date on or before the clock."""
    d = day(v)
    if not d or d > clock:
        errors.append(f'(3) {where}: {v} is not a date on or before the demo clock')
    return d


def sent_by(where, rec):
    """A response with a due date, a sent date on or before it, and a record on file."""
    s, due = done(f'{where} sent', rec.get('sent')), day(rec.get('due') or rec.get('dispute_by'))
    if s and due and s > due:
        errors.append(f'(3) {where}: sent {s}, after its due date {due}')
    if 'record' in rec and not on_file(rec['record']):
        errors.append(f"(8) {where}: its record {rec['record']} is not on file")
    return s


# (1) Deliveries.
dels, yamls = {}, {}
for d in reg.get('deliveries') or []:
    dels[d['id']] = d
    done(f"{d['id']} delivered", d.get('delivered'))
    for f in d.get('files') or []:
        if not on_file(f.get('path')):
            errors.append(f"(1) {d['id']}: {f.get('path')} is not on file")
        elif digest(f['path']) != f.get('sha256'):
            errors.append(f"(1) {d['id']}: {f['path']} has changed since it was delivered")
        elif f['path'].endswith('.yaml'):
            yamls[d['id']] = yaml.safe_load(open(os.path.join(ROOT, f['path']), encoding='utf-8'))


def delivery(key, where):
    if key not in dels:
        errors.append(f'(1) {where}: names delivery {key}, which the register does not hold')
    return yamls.get(key) or {}


# (2) Cited paths.
answered = {c['path']: c for c in reg.get('cited_paths') or []}
responses = {r['response']['id'] for r in reg.get('annual_reviews') or [] if r.get('response')}
responses |= {e['response']['id'] for e in reg.get('external_audits') or [] if e.get('response')}
for c in answered.values():
    if c.get('response') not in responses or not c.get('shows'):
        errors.append(f"(2) {c['path']}: names no response of the register, or not what the record shows")
for d in dels.values():
    for f in d.get('files') or []:
        if not on_file(f.get('path')):
            continue
        for p in sorted(set(PATHS.findall(open(os.path.join(ROOT, f['path']), encoding='utf-8').read()))):
            if '*' not in p and not on_file(p) and p not in answered:
                errors.append(f"(2) {d['id']}: cites {p}, which does not exist and no response answers")


# (4) Dispositions.
def dispose(where, found, disp, first, closures=None):
    """Hold each disposition to the delivered findings and the POA&M."""
    ids = [x['id'] for x in disp]
    if sorted(ids) != sorted(found) or len(set(ids)) != len(ids):
        errors.append(f'(4) {where}: the dispositions {sorted(set(found) ^ set(ids)) or "repeat a finding"} do not match the report')
    for x in disp:
        fid, route, items = x['id'], x.get('route'), [poam.get(p) for p in x.get('poam') or []]
        if route not in ROUTES:
            errors.append(f'(4) {fid}: the route is one of {", ".join(ROUTES)}')
            continue
        if route in ('existing', 'reopened', 'new'):
            if not items or None in items:
                errors.append(f'(4) {fid}: names a POA&M item that does not exist')
                continue
            if any(i['status'] == 'Completed' and not (day((i.get('closure') or {}).get('date')) and day(i['closure']['date']) >= first)
                   for i in items):
                errors.append(f'(4) {fid}: a {route} route names a Completed item, so the finding has no open plan')
        if route == 'reopened' and not any(day(c.get('date')) and day(c['date']) >= first
                                           for i in items for c in i.get('corrections') or []):
            errors.append(f'(4) {fid}: a reopened item records the reopening as a correction dated on or after {first}')
        if route == 'new' and not any(fid in str(i['source'].get('ref')) for i in items):
            errors.append(f"(4) {fid}: a new item's source names the finding")
        if route == 'contested':
            if not x.get('shown_by') or not day(x.get('dispute_by')):
                errors.append(f'(4) {fid}: a contested finding names its records and the dispute date')
            for p in x.get('shown_by') or []:
                if not on_file(p) and p not in answered:
                    errors.append(f'(4) {fid}: it is contested on {p}, which is not on file')
        if route == 'closed':
            c = (closures or {}).get(fid)
            if not c or str(c[0]).lower() != 'closed' or day(c[1]) != day(x.get('closed')):
                errors.append(f"(4) {fid}: the outside party's report does not show it closed on {x.get('closed')}")


# (5) Security Control Assessment.
pentest = {e['id']: e for e in load('tools', 'pentest', 'pentest.yaml')['engagements']}
issm = {l['holder'] for l in load('tools', 'appointments', 'register.yaml')['letters'] if l['role'] == 'ISSM' and l.get('status') == 'current'}
for r in reg.get('annual_reviews') or []:
    rid = r['id']
    scope, report = delivery(r.get('scope'), rid), delivery(r.get('report'), rid)
    opens = day(r.get('fieldwork_opens'))
    sched = scope.get('schedule') or {}
    if scope and opens != day((sched.get('fieldwork') or {}).get('opens')):
        errors.append(f'(5) {rid}: fieldwork opens on a date the scope does not give')
    if scope and (day((r.get('cssp_notice') or {}).get('due')) != day(sched.get('cssp_notice_by'))
                  or day((r.get('response') or {}).get('due')) < day(sched.get('report_due'))):
        errors.append(f'(5) {rid}: the CSSP notice and the response are due when the scope says')
    steps = {s['step']: s for s in scope.get('approval_steps') or []}
    got = {a['step']: a for a in r.get('approvals') or []}
    if set(steps) != set(got):
        errors.append(f'(5) {rid}: an approval for each of the scope steps {sorted(steps)}')
    for n, a in got.items():
        s = steps.get(n) or {}
        g = done(f'{rid} step {n}', a.get('given'))
        if not str(s.get('by', '')).startswith(str(a.get('by'))):
            errors.append(f"(5) {rid} step {n}: given by {a.get('by')}, not the {s.get('by')} the scope names")
        if g and (g > day(s.get('requested_by', g)) or (opens and g >= opens)):
            errors.append(f'(5) {rid} step {n}: given {g}, after its requested date or once fieldwork had opened')
        if not on_file(a.get('record')):
            errors.append(f"(8) {rid} step {n}: its record {a.get('record')} is not on file")
    roe = next((a for n, a in got.items() if 'rules of engagement' in str(steps.get(n, {}).get('what', '')).lower()
                or 'ROE' in str(steps.get(n, {}).get('what', ''))), None)
    eng = next((e for e in pentest.values() if (e.get('roe') or {}).get('id') == r.get('rules_of_engagement')), None)
    if not roe or roe.get('by') not in issm or not eng or day(eng['roe'].get('approved')) != day(roe.get('given')):
        errors.append(f"(5) {rid}: the rules of engagement {r.get('rules_of_engagement')} are approved by the ISSM in office, as the pentest register records")
    ev = r.get('evidence_furnished') or {}
    if day(ev.get('date')) and day(scope.get('evidence_requested_by')) and day(ev['date']) > day(scope['evidence_requested_by']):
        errors.append(f'(5) {rid}: evidence went after the date the scope asked for it')
    if not on_file(ev.get('record')):
        errors.append(f"(8) {rid}: the evidence record {ev.get('record')} is not on file")
    if r.get('cssp_notice'):
        sent_by(f'{rid} CSSP notice', r['cssp_notice'])
    if r.get('response'):
        sent_by(f'{rid} response', r['response'])
    if report:
        if r.get('controls_in_scope') != (report.get('totals') or {}).get('controls_determined'):
            errors.append(f'(5) {rid}: the report determined a different number of controls than the scope set')
        if day(r.get('next_review_due')) != day(report.get('next_review_due')):
            errors.append(f'(5) {rid}: the next review is due when the report says')
        dispose(rid, [f['id'] for f in report.get('findings') or []], r.get('findings') or [], day(r.get('first_reported')) or clock)


# (6) Internal audit.
ia = reg.get('internal_audit') or {}
ch = ia.get('charter') or {}
cy = delivery(ch.get('delivery'), 'charter')
if not ch.get('outside_program') or 'outside' not in str((cy.get('independence') or {}).get('reports_to', '')):
    errors.append("(6) the charter's reporting line sits outside the program")
if cy and (day(ch.get('next_review')) != day((cy.get('review') or {}).get('next_due')) or str(ch.get('version')) != str(cy.get('charter_version'))):
    errors.append('(6) the charter entry gives its version and next review as the charter does')
pl = ia.get('plan') or {}
py = delivery(pl.get('delivery'), 'plan')
start, years = day(pl.get('cycle_start')), pl.get('coverage_years', 2)
engs = {e['id']: e for e in ia.get('engagements') or []}
if py and {e['id']: day(e['report_due']) for e in py.get('engagements') or []} != {k: day(v['report_due']) for k, v in engs.items()}:
    errors.append("(6) the engagements and their report dates are the plan's")
documents = set(load('tools', 'policy', 'framework.yaml')['documents'])
cov = ia.get('coverage') or {}
if set(cov) != documents:
    errors.append(f'(6) the coverage maps every registered document, and only those: {sorted(documents ^ set(cov))}')
for k, e in cov.items():
    due = day((engs.get(e) or {}).get('report_due'))
    if not due or not start or due > start.replace(year=start.year + years):
        errors.append(f'(6) {k}: audited by {e}, which does not report within {years} years of the cycle start')
for rp in ia.get('reports') or []:
    eid = rp.get('engagement')
    y = delivery(rp.get('delivery'), eid)
    if eid not in engs or (y and y.get('engagement') != eid):
        errors.append(f'(6) {eid}: a report for an engagement the plan does not hold')
    if y and (day(rp.get('report_date')) != day(y.get('report_date')) or day(rp['responses'].get('due')) != day(y.get('management_responses_due'))):
        errors.append(f"(6) {eid}: the report and response dates are the report's")
    sent_by(f'{eid} management responses', rp.get('responses') or {})
    found = {f['id']: f for f in y.get('findings') or []}
    mine = {f['id']: f for f in rp.get('findings') or []}
    if set(found) != set(mine):
        errors.append(f'(6) {eid}: the findings {sorted(set(found) ^ set(mine))} differ from the report')
    for fid, f in mine.items():
        g = found.get(fid) or {}
        if g and (f.get('rating') != g.get('rating') or day(f.get('due')) != day(g.get('due'))):
            errors.append(f"(6) {fid}: its rating and due date are the report's")
        if not f.get('jira'):
            errors.append(f'(6) {fid}: names its tracking record')
        item = poam.get(f.get('poam'))
        if f.get('poam') and (not item or fid not in str(item['source'].get('ref'))):
            errors.append(f"(6) {fid}: names a POA&M item that does not exist or does not name it")
        if day(f.get('due')) and day(f['due']) < clock and not item:
            errors.append(f'(6) {fid}: past its due date {f["due"]} with no POA&M item')
    highs = [fid for fid, f in mine.items() if f.get('rating') == 'High']
    if highs:
        h = rp.get('high_to_ao') or {}
        if y and day(h.get('due')) != day(y.get('high_finding_to_ao_by')):
            errors.append(f"(6) {eid}: the High finding's date to the AO is the report's")
        sent_by(f'{eid} High finding to the AO', h)


# (7) External audits.
for x in reg.get('external_audits') or []:
    xid = x['id']
    n, res = delivery(x.get('notice'), xid), delivery(x.get('results'), xid)
    it = x.get('intake') or {}
    for k in ('body', 'authority', 'scope', 'accountable', 'coordinator'):
        if not it.get(k):
            errors.append(f'(7) {xid}: the intake record names its {k}')
    done(f'{xid} intake', it.get('date'))
    if not on_file(it.get('record')):
        errors.append(f"(8) {xid}: the intake record {it.get('record')} is not on file")
    pc = x.get('points_of_contact') or {}
    if n and day(pc.get('due')) != day((n.get('dates') or {}).get('poc_confirmation_due')):
        errors.append(f"(7) {xid}: the points of contact are due when the notice says")
    if not pc.get('daily_on_site') or not pc.get('alternate') or pc.get('daily_on_site') == pc.get('alternate'):
        errors.append(f'(7) {xid}: names a daily on-site contact and a different alternate')
    sent_by(f'{xid} points of contact', pc)
    due = {1: (n.get('dates') or {}).get('first_tranche_due'), 2: (n.get('dates') or {}).get('second_tranche_due')}
    for t in x.get('tranches') or []:
        rv, s = done(f"{xid} tranche {t['tranche']} review", t.get('releasability_review')), sent_by(f"{xid} tranche {t['tranche']}", t)
        if n and day(t.get('due')) != day(due.get(t['tranche'])):
            errors.append(f"(7) {xid} tranche {t['tranche']}: due when the notice says")
        if rv and s and rv > s:
            errors.append(f"(7) {xid} tranche {t['tranche']}: released before its releasability review")
    asked = {e['id']: e for e in n.get('evidence_requests') or []}
    got = {e['id']: e for e in x.get('requests') or []}
    if set(asked) != set(got):
        errors.append(f'(7) {xid}: an entry for each evidence request, missing or extra {sorted(set(asked) ^ set(got))}')
    for eid, e in got.items():
        if e.get('furnished') not in ('full', 'partial', 'statement'):
            errors.append(f'(7) {xid} {eid}: furnished in full, in part, or by a statement that it does not exist')
        if e.get('late'):
            done(f'{xid} {eid} late', e['late'])
    if not on_file(x.get('furnished_record')):
        errors.append(f"(8) {xid}: the furnished evidence record {x.get('furnished_record')} is not on file")
    if x.get('response'):
        sent_by(f'{xid} response', x['response'])
    if res:
        closures = {f['id']: (f.get('status'), f.get('closed')) for f in res.get('findings') or []}
        dispose(xid, list(closures), x.get('findings') or [], day(res.get('report_date')) or clock, closures)


# (8) The plan points here.
plan = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Compliance-Program-Plan.md'), encoding='utf-8').read()
for num, title in ((3, 'Security Control Assessment Scope and Methodology'), (4, 'Internal Audit Program'), (5, 'External Audit Coordination')):
    sec = re.split(rf'\n## {num}\. {title}\n', plan)
    if len(sec) < 2 or 'tools/compliance/audits.yaml' not in sec[1].split('\n## ', 1)[0]:
        errors.append(f"(8) the Compliance Program Plan's Section {num} does not point to tools/compliance/audits.yaml")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
open_ = sum(1 for r in reg.get('annual_reviews') or [] for f in r.get('findings') or [] if f.get('route') != 'closed')
print(f"Audit register: {len(dels)} deliveries unchanged, {len(reg.get('annual_reviews') or [])} annual review, "
      f"{len(ia.get('reports') or [])} internal audit report, {len(reg.get('external_audits') or [])} external audit, "
      f"and {open_} annual review findings each with a disposition")
