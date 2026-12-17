"""Check KESTREL's policy framework against the SCTM and the wiki. GV-1.1.1 to GV-1.1.3.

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

Run from the repository root: python tools/policy/check.py [framework.yaml] [sctm.md]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
fw = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))
sctm = open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'docs', '05-sctm', 'index.md'), encoding='utf-8').read()
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []


def day(v):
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

if errors:
    print('\n'.join(errors))
    sys.exit(1)
held = sum(1 for s in stmts.values() if not s.get('holder'))
print(f'{len(stmts)} families mapped, {held} by KESTREL statements and {len(stmts) - held} held outside KESTREL, '
      f'across {len(docs)} documents in three tiers')
