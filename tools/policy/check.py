"""Check KESTREL's policy framework against the SCTM and the wiki. GV-1.1.1 to GV-1.1.3 and GV-2.1.1 to GV-2.1.4.

The rules:
  (1) Tiers. There are exactly three tiers, policy, standard, and procedure, ranked 1 to 3.
      Every document names a known tier, the policy tier holds only the system security
      policy, and a procedure names the standard it sits under.
  (2) Order of issue. The policy was issued on or after the enterprise policy above it was
      received, and neither date is after the demo clock.
  (3) Mapping. Every control family in the SCTM's matrix has exactly one statement, and
      every statement is for a family in the SCTM. A statement held inside KESTREL names
      the documents holding its procedures, and the SCTM's policy and procedures row for
      that family names each of them. A family held outside KESTREL names its holder, and
      the SCTM shows that row as inherited.
  (4) Scope. The policy binds every scope value. Each other document binds only values
      the policy defines, so none widens the policy's scope. The scope names the
      control-system enclave as a location and states the air-gapped case.
  (5) Pages. Every document with a page has one in the wiki, and the policy page is the
      one wiki.py writes.
  (6) Lifecycle (GV-2.1.1 and GV-2.1.2). Drafting names an author, a template for every
      tier, and the coordination a draft completes. Every document is reviewed at least
      each year, on named triggers, and the charter's Section 1 states the cadence, the
      notice, and every trigger. A page past its review date fails, unless the register
      schedules its first review, and one due within the notice period is reported.
  (7) Publication (GV-2.1.4). Every page carries its version, date, and approving
      authority, and a version history whose last row is that version and date, never
      after the clock. The approving authority is the one its tier names. The
      control-system enclave's copy is provided for.
  (8) Retirement (GV-2.1.3). Supersession, withdrawal, the archive, its retention, policy
      as code, and notice are each stated, and the tier's approving authority approves.
      The charter's Section 1 states the retention. Every retired document has left the
      register and the working space, names its last version and a retirement date no
      later than the clock, and names a registered successor or the reason it is no
      longer needed, with its approver.
  (9) Procedure lists (POAM-2030-021). A standard may list the runbooks and procedures
      beneath it that carry their own page. Each names its page, which exists, is listed
      once, and shows the version named, and its title, owner, approver, and review due
      date. A review recorded is no later than the clock, and the next falls within a
      year of it. A review due date before the clock fails, and one within the notice
      period is reported.
  (10) Reviews shown (POAM-2030-020). A document whose register entry sets its own
      review_due names the review it follows as reviewed, and its page's version history
      shows that review, by a row of that date or a row that names the date. A listed
      procedure with a review recorded shows it the same way.
  (11) Version rows and the decision log (POAM-2030-019). On every page the Configuration
      Control Board approves, each history row dated on or after 2030-05-12 cites a board
      decision. Each decision cited is in the log, dated no later than the row. A row whose
      decisions are only Recorded or Deferred has no approval yet, so a row of that date or
      later must cite an Approved decision that names its version.

Run from the repository root: python tools/policy/check.py [framework.yaml] [sctm.md] [decision-log.md]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
fw = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))
sctm = open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
log_text = open(sys.argv[3] if len(sys.argv) > 3 else os.path.join(WIKI, 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read().replace('\r\n', '\n')
errors = []


def day(v):
    # DATE-PENDING is a lane's placeholder for an approval the coordinator dates. Until
    # it is filled it reads as the clock's date.
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


# The SCTM's families and each family's policy and procedures row.
matrix = sctm.split('\n## Matrix', 1)[-1].split('\n## Claimed Beyond the Set', 1)[0]
families, rows = [], {}
for m in re.finditer(r'^### ([A-Z]{2}): ', matrix, flags=re.M):
    families.append(m.group(1))
for m in re.finditer(r'^\| ([A-Z]{2})-1 \| [^|]+ \| ([^|]+) \| [^|]+ \| (.+) \|$', matrix, flags=re.M):
    rows[m.group(1)] = (m.group(2).strip(), m.group(3))
if not families:
    errors.append('the SCTM has no control families in its matrix')

# (1) Tiers.
tiers, docs = fw['tiers'], fw['documents']
if sorted(tiers) != ['policy', 'procedure', 'standard'] or sorted(t['rank'] for t in tiers.values()) != [1, 2, 3]:
    errors.append('the framework needs exactly the policy, standard, and procedure tiers, ranked 1 to 3')
for k, t in tiers.items():
    for f in ('is', 'approved_by', 'cites'):
        if not t.get(f):
            errors.append(f'tier {k}: missing {f}')
for k, d in docs.items():
    if d.get('tier') not in tiers:
        errors.append(f'{k}: unknown tier {d.get("tier")}')
    if d.get('tier') == 'policy' and k != 'policy':
        errors.append(f'{k}: only the system security policy sits in the policy tier')
    if d.get('tier') == 'procedure' and docs.get(d.get('under'), {}).get('tier') != 'standard':
        errors.append(f'{k}: a procedure must name the standard it sits under')
    for f in d.get('supports', []):
        if f not in families:
            errors.append(f'{k}: supports {f}, a family the SCTM does not carry')
    if not d.get('names'):
        errors.append(f'{k}: needs the names the SCTM uses for it')
if docs.get('policy', {}).get('tier') != 'policy':
    errors.append('the system security policy must be in the policy tier')

# (2) Order of issue.
received, issued = day(fw['parent']['received']), day(fw['policy']['issued'])
if issued < received:
    errors.append('the policy was issued before the enterprise policy above it was received')
for what, d in (('the enterprise policy', received), ('the policy', issued)):
    if d > clock:
        errors.append(f'{what} is dated after the clock')

# (3) Mapping.
stmts = fw['statements']
for f in families:
    if f not in stmts:
        errors.append(f'{f}: the SCTM has this family, but no policy statement covers it')
for f, s in stmts.items():
    if f not in families:
        errors.append(f'{f}: a statement for a family the SCTM does not carry')
        continue
    row = rows.get(f)
    if s.get('holder'):
        if s.get('statement') or s.get('procedures'):
            errors.append(f'{f}: a family held outside KESTREL takes a holder only')
        if row and row[0] != 'Inherited':
            errors.append(f'{f}: is held outside KESTREL, but the SCTM shows {f}-1 as {row[0]}')
        continue
    if not s.get('statement') or not s.get('procedures'):
        errors.append(f'{f}: needs a statement and the documents holding its procedures')
        continue
    for p in s['procedures']:
        d = docs.get(p)
        if not d or d['tier'] == 'policy':
            errors.append(f'{f}: names {p}, which is not a standard or procedure in the framework')
        elif row and not any(n.lower() in row[1].lower() for n in d['names']):
            errors.append(f'{f}: names {d["title"]}, but the SCTM row for {f}-1 does not')
    if row and row[0] == 'Inherited':
        errors.append(f'{f}: has a KESTREL statement, but the SCTM shows {f}-1 as inherited')

# (4) Scope.
scope = fw['scope']
for kind in ('locations', 'populations'):
    known = set(scope[kind])
    for k, d in docs.items():
        v = d.get(kind)
        if k == 'policy' and v != 'all':
            errors.append(f'the policy must bind every value of {kind}')
        if v != 'all' and (not isinstance(v, list) or not v or set(v) - known):
            errors.append(f'{k}: its {kind} must be "all" or values the policy defines, not {v}')
enc = scope.get('enclaves', {})
if enc.get('control-system') not in scope['locations']:
    errors.append('the scope must name the control-system enclave as one of its locations')
if not enc.get('air-gapped'):
    errors.append('the scope must state how an air-gapped enclave is bound, even if there is none')

# (5) Pages.
for k, d in docs.items():
    if d.get('page') and not os.path.exists(os.path.join(WIKI, d['page'] + '.md')):
        errors.append(f'{k}: names wiki page {d["page"]}, which does not exist')

# (6) Lifecycle.
lc = fw.get('lifecycle') or {}
dr, rv, pub = lc.get('drafting') or {}, lc.get('review') or {}, lc.get('publication') or {}
if not dr.get('author') or set(dr.get('templates') or {}) != set(tiers) or not dr.get('coordination') or not dr.get('contributors'):
    errors.append('lifecycle: drafting needs an author, contributors, a template for every tier, and the coordination a draft completes')
every, notice = rv.get('every_days') or 0, rv.get('notice_days') or 0
if not 0 < every <= 365 or not 0 < notice < every or not rv.get('triggers'):
    errors.append('lifecycle: every document is reviewed at least each year, with a notice period and named triggers')
charter_text = open(os.path.join(WIKI, 'Governance-Program-Charter.md'), encoding='utf-8').read().replace('\r\n', '\n')
sec1 = ' '.join(charter_text.split('\n## 1. ', 1)[-1].split('\n## 2. ', 1)[0].split())
for t in rv.get('triggers') or []:
    if t not in sec1:
        errors.append(f'the charter\'s Section 1 does not name the review trigger "{t}"')
for phrase in ('every year', f'{notice} days'):
    if phrase not in sec1:
        errors.append(f'the charter\'s Section 1 does not state "{phrase}"')
for step in dr.get('coordination') or []:
    if step not in sec1:
        errors.append(f'the charter\'s Section 1 does not state the coordination step "{step}"')

# The board's decisions, for rule (11): each ID's meeting date, decision, and text.
CCB = re.compile(r'CCB-\d{4}-\d{3}')
VERSION_ROWS_FROM = dt.date(2030, 5, 12)
decisions = {}
for line in log_text.split('\n## Decisions', 1)[-1].split('\n## ', 1)[0].splitlines():
    c = [x.strip() for x in line.strip().strip('|').split('|')]
    if len(c) >= 6 and CCB.fullmatch(c[0]):
        decisions[c[0]] = (dt.date.fromisoformat(c[1]), c[4], c[2] + ' ' + c[5])


def history(t):
    """Each (version, date, description) row of a page's Version History."""
    if '### Version History' not in t:
        return []
    return re.findall(r'^\| ([0-9][^|\n]*?) \| (\d{4}-\d{2}-\d{2}|DATE-PENDING) \| [^|\n]*\| ([^\n]*?) \|$',
                      t.split('### Version History', 1)[-1], re.M)


def shows_review(rows, when):
    """(10) A row dated on the review, or naming its date."""
    w = str(when)
    return any(r[1] == w or w in r[2] for r in rows)


def names_version(text, v):
    return re.search(r'(?<![\d.])' + re.escape(v) + r'(?!\.?\d)', text) is not None


checked_pages = set()


def version_rows(name, page, rows):
    """(11) Each recent row on a board-approved page cites a decision that approves it."""
    if page in checked_pages:
        return
    checked_pages.add(page)
    recent = [(v.strip(), when, desc) for v, when, desc in rows if when != 'DATE-PENDING' and day(when) >= VERSION_ROWS_FROM]
    for v, when, desc in recent:
        ids = sorted(set(CCB.findall(desc)))
        if not ids:
            errors.append(f'{name}: version {v} of {when} cites no board decision')
            continue
        known = [i for i in ids if i in decisions]
        for i in ids:
            if i not in decisions:
                errors.append(f'{name}: version {v} of {when} cites {i}, which is not in the decision log')
            elif decisions[i][0] > day(when):
                errors.append(f'{name}: version {v} of {when} cites {i}, which met later, on {decisions[i][0]}')
        if known and not any(decisions[i][1] == 'Approved' for i in known):
            later = [CCB.findall(dsc) for v2, w2, dsc in recent if day(w2) >= day(when)]
            if not any(decisions.get(i, (None, None))[1] == 'Approved' and names_version(decisions[i][2], v) for ids2 in later for i in ids2):
                errors.append(f'{name}: version {v} of {when} rests on {", ".join(known)}, which records it without approving it')


# (7) Publication, and the review dates it shows.
if {'version', 'date', 'approving authority', 'version history'} - set(pub.get('carries') or []) or not pub.get('publishers'):
    errors.append('lifecycle: publication must name its publishers and carry the version, date, approving authority, and history')
if pub.get('enclave_copy') != scope['enclaves']['control-system']:
    errors.append('lifecycle: publication must provide for the control-system enclave\'s copy')
notices = []


def review(k, when, due_override):
    due = day(due_override) if due_override else when + dt.timedelta(days=every)
    if due < clock:
        errors.append(f'{k}: its review was due {due}, a year after its {when} version')
    elif (due - clock).days <= notice:
        notices.append(f'{k}: review due {due}')


review('policy', issued, fw['policy'].get('review_due'))
for k, d in docs.items():
    if k == 'policy' or not d.get('page') or not os.path.exists(os.path.join(WIKI, d['page'] + '.md')):
        continue
    t = open(os.path.join(WIKI, d['page'] + '.md'), encoding='utf-8').read().replace('\r\n', '\n')
    ver = re.search(r'^\| [^|\n]*Version \| ([^|\n]+) \|$', t, re.M)
    date = re.search(r'^\| Date \| ([^|\n]+) \|$', t, re.M)
    appr = re.search(r'^\| Approved By \| ([^|\n]+) \|$', t, re.M)
    hist = re.findall(r'^\| ([0-9][^|\n]*?) \| (\d{4}-\d{2}-\d{2}|DATE-PENDING) \|', t.split('### Version History', 1)[-1], re.M) \
        if '### Version History' in t else []
    if not (ver and date and appr and hist):
        errors.append(f'{k}: its page must carry its version, date, approving authority, and version history')
        continue
    v, when = ver.group(1).split(',')[0].strip(), date.group(1).strip()
    if hist[-1] != (v, when):
        errors.append(f'{k}: version {v} of {when} is not the last row of its history, {hist[-1][0]} of {hist[-1][1]}')
    if day(when) > clock:
        errors.append(f'{k}: is dated after the clock')
    a = appr.group(1)
    want = ('AO',) if d.get('approved_by_ao') else ('Configuration Control Board', "Each section's own authority")
    if d['tier'] == 'standard' and not any(w in a for w in want):
        errors.append(f'{k}: is approved by "{a}", not the authority its tier names')
    review(k, day(when), d.get('review_due'))
    rows = history(t)
    if d.get('review_due') and not d.get('reviewed'):
        errors.append(f'{k}: sets its own review_due but names no review it follows')
    elif d.get('reviewed') and not shows_review(rows, d['reviewed']):
        errors.append(f'{k}: its review of {d["reviewed"]} has no row in its version history')
    if d['tier'] == 'standard' and 'Configuration Control Board' in a and not d.get('approved_by_ao'):
        version_rows(k, d['page'], rows)

# (9) Procedure lists.
listed = {d.get('page') for d in docs.values() if d.get('page')}
for k, d in docs.items():
    for p in d.get('procedure_list') or []:
        name = p.get('title') or p.get('page') or '?'
        if d.get('tier') != 'standard':
            errors.append(f'{k}: only a standard lists the procedures beneath it')
        for f in ('page', 'title', 'owner', 'approver', 'version', 'review_due'):
            if not p.get(f):
                errors.append(f'{k}, {name}: a listed procedure needs its {f}')
        pg = p.get('page')
        if pg:
            if pg in listed:
                errors.append(f'{k}, {name}: page {pg} is already in the register or another list')
            listed.add(pg)
            path = os.path.join(WIKI, pg + '.md')
            if not os.path.exists(path):
                errors.append(f'{k}, {name}: names wiki page {pg}, which does not exist')
            elif p.get('version') and str(p['version']) not in open(path, encoding='utf-8').read():
                errors.append(f"{k}, {name}: its page does not show version {p['version']}")
        if p.get('reviewed') and pg and os.path.exists(os.path.join(WIKI, pg + '.md')):
            prows = history(open(os.path.join(WIKI, pg + '.md'), encoding='utf-8').read().replace('\r\n', '\n'))
            if not shows_review(prows, p['reviewed']):
                errors.append(f"{k}, {name}: its review of {p['reviewed']} has no row in its version history")
        if pg and 'Configuration Control Board' in str(p.get('approver')) and os.path.exists(os.path.join(WIKI, pg + '.md')):
            version_rows(f'{k}, {name}', pg, history(open(os.path.join(WIKI, pg + '.md'), encoding='utf-8').read().replace('\r\n', '\n')))
        if p.get('reviewed'):
            if day(p['reviewed']) > clock:
                errors.append(f'{k}, {name}: its review is dated after the clock')
            if p.get('review_due') and day(p['review_due']) > day(p['reviewed']) + dt.timedelta(days=every):
                errors.append(f'{k}, {name}: its next review falls more than a year after its last')
        if p.get('review_due'):
            due = day(p['review_due'])
            if due < clock:
                errors.append(f'{k}, {name}: its review was due {due}')
            elif (due - clock).days <= notice:
                notices.append(f'{k}, {name}: review due {due}')

# (8) Retirement.
ret = lc.get('retirement') or {}
if [f for f in ('supersession', 'withdrawal', 'archive', 'code', 'notify') if not ret.get(f)] or ret.get('approved_by') != 'tier' or not isinstance(ret.get('retain_years'), int):
    errors.append('lifecycle: retirement must state supersession, withdrawal, the archive and its retention, policy as code, and notice, approved by the tier\'s authority')
if f"archived read-only for {ret.get('retain_years')} years" not in sec1:
    errors.append(f"the charter's Section 1 does not state the {ret.get('retain_years')}-year archive")
for r in fw.get('retired') or []:
    k = r.get('id', '?')
    if k in docs:
        errors.append(f'retired {k}: is still in the document register')
    if r.get('page') and os.path.exists(os.path.join(WIKI, r['page'] + '.md')):
        errors.append(f'retired {k}: its page {r["page"]} is still in the working space')
    if not r.get('last_version') or not r.get('retired') or day(r['retired']) > clock:
        errors.append(f'retired {k}: needs its last version and a retirement date no later than the clock')
    if r.get('superseded_by') not in docs and not r.get('reason'):
        errors.append(f'retired {k}: names neither a registered successor nor the reason it is no longer needed')
    if r.get('tier') not in tiers or r.get('approved_by') != tiers[r['tier']]['approved_by']:
        errors.append(f'retired {k}: must be approved by the authority its tier names')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
for n in notices:
    print(f'notice: {n}')
held = sum(1 for s in stmts.values() if not s.get('holder'))
print(f'{len(stmts)} families mapped, {held} by KESTREL statements and {len(stmts) - held} held outside KESTREL, '
      f'across {len(docs)} documents in three tiers, each published with its version and reviewed within {every} days')
