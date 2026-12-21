"""Check the classified data spillage register. RS-3.5.1 to RS-3.5.4, under IRP Section 6.

The rules:
  (1) Scope. Every store in the data catalog belongs to exactly one copy class or is
      excluded with a reason, and every class's stores are in the catalog. Every class a
      class feeds exists, and every arrival lands in a class.
  (2) Each class names its owner, how it is traced, how replication stops, how access is
      suspended, its media, its sanitization method, and its clean replacement.
  (3) Methods. Flash-backed media is destroyed and cloud copies are cryptographically
      erased. Every backup copy in the immutability register is covered by the backups
      class, and a copy no account can unlock is sanitized by destroying its key.
  (4) Holds. Only the PSO and the AO release a held copy or account, and every action is
      verified by someone other than its performer and recorded.
  (5) Fleet. No onboard copy is held or sanitized while its aircraft is in flight.
  (6) Reporting. The PSO, the AO, the original classification authority, and the IL6
      enclave's owner are told, no path uses a KESTREL system or the Microsoft 365 tenant,
      and IRP Section 6's reporting table matches the register. The accountable roles are
      named by position, and Section 6 names every copy class's owner.

Run from the repository root: python infra/response/check_spillage.py [spillage.yaml] [irp-page]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'spillage.yaml'), encoding='utf-8'))
irp = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
cat = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'catalog', 'stores.yaml'), encoding='utf-8'))
imm = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'backup', 'immutability.yaml'), encoding='utf-8'))
TEAMS = {'Data Team', 'Platform Team', 'ML Team', 'IT Operations', 'Fleet Operations', 'Security Team', 'Mission Team 1', 'Mission Team 2'}
METHODS = {'cryptographic-erase', 'purge', 'destroy'}
FIELDS = ('what', 'owner', 'traced_by', 'stop_replication', 'suspend', 'media', 'sanitize', 'replacement')
errors = []

m = re.search(r'^## 6\. .*?(?=^## |\Z)', irp, re.S | re.M)
sec6 = m.group(0) if m else ''

# (1) Scope.
stores = {s['id'] for s in cat.get('stores') or []}
known = stores | {s['id'] for s in cat.get('excluded') or []}
classes = {c.get('id'): c for c in reg.get('copy_classes') or []}
placed = {}
for c in classes.values():
    for s in c.get('stores') or []:
        if s not in known:
            errors.append(f"(1) {c['id']}: {s} is not a store in the data catalog")
        if s in placed:
            errors.append(f"(1) {s} is in both {placed[s]} and {c['id']}")
        placed[s] = c['id']
    for f in c.get('feeds') or []:
        if f not in classes:
            errors.append(f"(1) {c['id']}: feeds {f}, which is not a copy class")
excluded = {e.get('store'): e for e in reg.get('excluded') or []}
for s in sorted(stores):
    if s not in placed and not (excluded.get(s) or {}).get('reason'):
        errors.append(f'(1) {s} is in the data catalog but in no copy class, and is not excluded with a reason')
    if s in placed and s in excluded:
        errors.append(f'(1) {s} is both in a copy class and excluded')
for a in reg.get('arrivals') or []:
    if a.get('lands_in') not in classes:
        errors.append(f"(1) the arrival '{a.get('path')}' lands in no copy class")

# (2) Each class.
for c in classes.values():
    for f in FIELDS:
        if not c.get(f):
            errors.append(f"(2) {c['id']}: needs {f}")
    if c.get('owner') not in TEAMS:
        errors.append(f"(2) {c['id']}: {c.get('owner')} is not an owning team")
    if c.get('sanitize') not in METHODS:
        errors.append(f"(2) {c['id']}: {c.get('sanitize')} is not cryptographic-erase, purge, or destroy")

# (3) Methods.
for c in classes.values():
    if c.get('media') == 'flash' and c.get('sanitize') != 'destroy':
        errors.append(f"(3) {c['id']}: flash-backed media holding classified content is destroyed")
    if c.get('media') == 'cloud' and c.get('sanitize') != 'cryptographic-erase':
        errors.append(f"(3) {c['id']}: a cloud copy is cryptographically erased, since its media cannot be reached")
bk = classes.get('backups') or {}
if 'backup-store' not in (bk.get('stores') or []):
    errors.append('(3) the backups class must hold the immutable backup store')
copies = dict(imm.get('repositories') or {}, **(imm.get('stores') or {}))
if any(v.get('mode') == 'compliance' for v in copies.values()) and (bk.get('locked_copies') != 'key-destruction' or bk.get('sanitize') != 'cryptographic-erase'):
    errors.append('(3) a compliance-mode copy cannot be deleted, so its backup set is sanitized by destroying its key')
if 'destroying that backup set\'s key' not in ' '.join(sec6.split()):
    errors.append("(3) IRP Section 6 must state that a locked copy is sanitized by destroying that backup set's key")

# (4) Holds and verification.
if set(reg.get('release') or []) != {'PSO', 'AO'}:
    errors.append('(4) only the PSO and the AO release a held copy or account')
v = reg.get('verification') or {}
if not v.get('by') or not {'method', 'media', 'serial', 'performer', 'verifier'} <= set(v.get('record') or []):
    errors.append('(4) every action is verified by a second person and recorded with its method, media, serial, performer, and verifier')

# (5) Fleet.
for c in classes.values():
    if c.get('owner') == 'Fleet Operations' and 'never in flight' not in str(c.get('stop_replication', '')):
        errors.append(f"(5) {c['id']}: an onboard copy is held only once its aircraft is on the ground, never in flight")

# (6) Reporting.
rep = reg.get('reporting') or {}
rows = rep.get('rows') or []
told = ' '.join(r.get('to', '') for r in rows)
for who in ('PSO', 'AO', 'original classification authority', 'IL6 enclave'):
    if who not in told:
        errors.append(f'(6) the {who} must be told of every spill')
never = rep.get('never_over') or []
if 'KESTREL systems' not in never or not any('Microsoft 365' in n for n in never):
    errors.append('(6) no report travels over a KESTREL system or the Microsoft 365 tenant')
for r in rows:
    if re.search(r'email|teams|jira|kestrel', str(r.get('path', '')), re.I):
        errors.append(f"(6) the report to {r.get('to')} travels over {r.get('path')}, which may hold the spill")
table = [tuple(c.strip() for c in x) for x in re.findall(r'^\| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$', sec6, re.M)]
want = [('Who is told', 'By whom', 'Deadline from discovery', 'Path')] + [(r['to'], r['by'], r['deadline'], r['path']) for r in rows]
if [t for t in table if not set(t[0]) <= {'-'}][:len(want)] != want:
    errors.append("(6) IRP Section 6's reporting table must match the register")
for r in rep.get('roles') or []:
    if not r.get('holder') or r['holder'] not in sec6:
        errors.append(f"(6) IRP Section 6 must name {r.get('holder')} for '{r.get('role')}'")
for c in classes.values():
    if c.get('owner') and c['owner'] not in sec6:
        errors.append(f"(6) IRP Section 6 must name {c['owner']}, which sanitizes {c['id']}")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(classes)} copy classes covering {len(placed)} stores, {len(excluded)} excluded, '
      f'{len(rows)} reporting rows, matched in IRP Section 6.')
