"""Check the forensic evidence store, its custody record, and the forensic toolchain.
RS-2.3.2 to RS-2.3.4, under IRP Section 4.

The rules:
  (1) Store. The bucket keeps every version under a compliance-mode lock at least as
      long as the longest fixed retention class, replicates nowhere, and the backup
      coverage baseline names its segment as covered elsewhere.
  (2) Isolation. The store's segment exists, provides only the evidence-intake contract
      to the security monitoring segment, and consumes no contract, so nothing in it
      reaches production. The segmentation test proves it from the segment.
  (3) Access. Every grant is a Security Team principal, no member is a Tier 0
      administrator, no grant holds a forbidden action, only the custodian changes locks
      or holds, the SOAR writer only adds, and the workstation never reaches an original.
      The rendered bucket policy matches the register.
  (4) Custody and retention. The custody record names an actor, a hash, and a reason,
      and every class, hold rule, and custody field is stated in the IRP.
  (5) Toolchain. The workstation sits in the store's segment with no sensor and no
      inbound service, every tool says what it examines, and findings and working copies
      sit under prefixes its grant reaches.
  (6) Detections. Every detection the threat detection register names for the store
      exists.

Run from the repository root:
  python infra/response/check_evidence.py [evidence-store] [forensics] [irp-page]
"""
import os, re, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')
args = sys.argv[1:] + [None] * 3


def y(*p):
    return yaml.safe_load(open(os.path.join(*p), encoding='utf-8'))


reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'evidence-store.yaml'), encoding='utf-8'))
fx = yaml.safe_load(open(args[1] or os.path.join(HERE, 'forensics.yaml'), encoding='utf-8'))
irp = open(args[2] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
segs = y(INFRA, 'network', 'segments.yaml')
flows = y(INFRA, 'network', 'flows.yaml')
restriction = y(INFRA, 'network', 'service-restriction.yaml')
backup = y(INFRA, 'backup', 'coverage.yaml')
endpoint = y(INFRA, 'endpoint', 'coverage.yaml')
tier0 = set(y(INFRA, 'identity', 'roles.yaml').get('tier0_administrators') or [])
td = y(INFRA, 'catalog', 'threat-detection.yaml')
errors = []
store = reg['store']
seg = store.get('segment')

# (1) Store.
lock = store.get('object_lock') or {}
fixed = [c['kept_years'] for c in reg['retention']['classes'] if isinstance(c.get('kept_years'), int)]
if lock.get('mode') != 'compliance':
    errors.append('the evidence store locks every version in compliance mode')
elif int(lock.get('default_retention_days') or 0) < 365 * max(fixed):
    errors.append(f'the default lock is shorter than the longest fixed retention class, {max(fixed)} years')
if store.get('versioning') != 'enabled':
    errors.append('Object Lock needs versioning enabled')
if store.get('platform_services') is not False or store.get('backup') != 'excluded' or 'alternate site' not in str(store.get('ilm')):
    errors.append('the evidence store replicates nowhere: platform services off, backup excluded, and no alternate site copy')
if seg not in (backup.get('covered_elsewhere') or {}):
    errors.append(f'{seg}: the backup coverage baseline must say why the evidence store is not backed up')

# (2) Isolation.
seg_ids = {s['id'] for s in segs['segments']}
if seg not in seg_ids:
    errors.append(f'{seg}: the evidence store sits in a segment the segment plan lacks')
contracts = flows['datacenter']['contracts']
provides = [c for c in contracts if c['provider'] == seg]
if [(c['name'], c['consumers']) for c in provides] != [('evidence-intake', ['dc-security-monitoring'])]:
    errors.append(f'{seg}: provides only the evidence-intake contract, to the security monitoring segment')
for c in contracts:
    if seg in c.get('consumers') or []:
        errors.append(f"{seg}: consumes {c['name']}, so something in it reaches another segment")
probe = segs.get('validation', {}).get('paths') or []
if not any(p.get('kind') == 'isolation' and seg in (p.get('from') or []) for p in probe):
    errors.append(f'{seg}: no segmentation test path proves the segment reaches nothing')

# (3) Access.
FORBIDDEN = set(reg.get('forbidden_actions') or [])
principals = store.get('principals') or {}
for name, p in principals.items():
    if not str(p.get('team', '')).startswith('Security Team'):
        errors.append(f'{name}: only the Security Team holds evidence store access')
    for m in set(p.get('members') or []) & tier0:
        errors.append(f'{name}: {m} administers Tier 0 systems the evidence may come from')
ALLOWED_PREFIXES = {'captures/', 'custody/', 'working/', 'findings/'}
for g in store.get('grants') or []:
    who, acts, pre = g['principal'], set(g['actions']), set(g.get('prefixes') or [])
    if who not in principals:
        errors.append(f'{who}: a grant to a principal the register does not define')
    if acts & FORBIDDEN:
        errors.append(f'{who}: holds {sorted(acts & FORBIDDEN)}, which could remove evidence or reopen the bucket')
    if not pre or pre - ALLOWED_PREFIXES:
        errors.append(f'{who}: a grant names its prefixes, among {sorted(ALLOWED_PREFIXES)}')
    if acts & {'s3:PutObjectRetention', 's3:PutObjectLegalHold'} and who != reg['retention']['legal_hold']['applied_by']:
        errors.append(f'{who}: only the evidence custodian extends locks and applies holds')
    if who == 'soar-evidence' and acts != {'s3:PutObject'}:
        errors.append('soar-evidence: the SOAR writer only adds captures and custody entries')
    if who == 'forensic-workstation' and pre & {'captures/', 'custody/'}:
        errors.append('forensic-workstation: the workstation never reaches an original or the custody record')
r = subprocess.run([sys.executable, os.path.join(HERE, 'evidence.py'), 'render', '--check'], capture_output=True, text=True)
if r.returncode:
    errors.append(r.stderr.strip() or r.stdout.strip())

# (4) Custody and retention.
fields = set(reg['custody']['fields'])
for f in ('actor', 'sha384', 'reason', 'prev', 'incident', 'location'):
    if f not in fields:
        errors.append(f'the custody record must carry {f}')
if reg['hashing'].get('algorithm') != 'sha384':
    errors.append('evidence is hashed with SHA-384 at ingest, as the custody record carries')
for c in reg['retention']['classes']:
    kept = c['kept_years']
    want = f"| {c['evidence']} | " + (f"{kept} year{'s' if kept != 1 else ''} after the incident closes" if isinstance(kept, int) else 'For the life of the system')
    if want not in irp and not (c.get('floor') and f"| {c['evidence']} | {c['floor']}" in irp):
        errors.append(f"IRP Section 4 does not state {c['evidence']!r} as the register keeps it")
lh = reg['retention']['legal_hold']
for t in lh['triggers']:
    if t not in irp:
        errors.append(f'IRP Section 4 does not list the legal hold trigger {t!r}')
if lh['released_by'] not in irp:
    errors.append('IRP Section 4 does not say who releases a legal hold')
if 'infra/response/evidence-store.yaml' not in irp:
    errors.append('IRP Section 4 does not point to the evidence store register')

# (5) Toolchain.
ws = fx['workstation']
if ws.get('segment') != seg:
    errors.append('the forensic workstation sits beside the evidence store, in its segment')
if ws.get('isolation', {}).get('segment_consumes') != 'none' or ws.get('isolation', {}).get('inbound') != 'none':
    errors.append('the workstation consumes no contract and takes no inbound connection')
asset = next((a for a in restriction['asset_types'] if a['id'] == 'forensic-workstation'), None)
if not asset or asset.get('services') or seg not in asset.get('placed_in', []):
    errors.append('the service restriction policy places the forensic workstation in its segment with no inbound service')
if not any(seg in (x.get('segments') or []) for x in endpoint['tenant']['device_discovery']['excluded']):
    errors.append(f'{seg}: device discovery must say why it does not probe the forensics segment')
for t in fx['tools']:
    if not t.get('examines') or not t.get('reads'):
        errors.append(f"{t.get('name')}: says what it examines and what it reads")
ws_grant = next((g for g in store['grants'] if g['principal'] == 'forensic-workstation'), {})
for k in ('working_copy', 'finding'):
    prefix = fx['binding'][k].split('{')[0]
    if prefix not in (ws_grant.get('prefixes') or []):
        errors.append(f'{k}: the workstation cannot reach {prefix}')

# (6) Detections.
names = set()
for path in sorted(os.listdir(os.path.join(INFRA, 'splunk', 'detections'))):
    for d in y(INFRA, 'splunk', 'detections', path)['detections']:
        names.add(d['name'])
entry = next((s for s in td['stores'] if s['store'] == 'forensic-evidence'), None)
if not entry:
    errors.append('forensic-evidence: the threat detection register does not watch the store')
else:
    for d in entry.get('detections') or []:
        if d not in names:
            errors.append(f'{d}: a detection the register names, which does not exist')

if errors:
    sys.exit('\n'.join(errors))
print(f"the evidence store locks every capture for {lock['default_retention_days']} days in its own segment, "
      f"{len(store['grants'])} Security Team grants, {len(reg['retention']['classes'])} retention classes in the IRP, "
      f"and {len(fx['tools'])} forensic tools on an isolated workstation")
