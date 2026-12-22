"""Check the eradication register. RS-3.4.1 to RS-3.4.3, under IRP Section 5.

The rules:
  (1) Persistence. Every class names a Splunk source that exists and a group the identity
      baseline defines, the classes cover every platform KESTREL runs, and the identity
      footholds (registrations, consent grants, and federation trusts) are among them.
      The rebuild criteria and the control-system reflash path are stated.
  (2) Rotation. Every kind of credential has a mechanism whose file exists and a stage,
      every rotation method in the secrets register and every service account kind maps
      to a kind, consumers come before vault access and the krbtgt key comes last, and
      the verification detection exists.
  (3) Closure. Each entry vector says how every instance is found and how closure is
      verified, a change record never counts, a missing fix carries a compensating
      control, and the vendor coordination steps close through this activity.
  (4) The gate. An incident closes only when persistence, rotation, and closure are
      recorded, and every record that is closed shows all three.
  (5) The IRP. Section 5 describes eradication and its gate.

Run from the repository root: python infra/response/check_eradication.py [register] [irp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 2
REG = yaml.safe_load(open(args[0] or os.path.join(HERE, 'eradication.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


SOURCES = {s['id'] for s in y('infra', 'splunk', 'sources.yaml')['sources']}
GROUPS = {g['group'] for g in y('infra', 'identity', 'roles.yaml')['groups']}
SECRETS = y('infra', 'identity', 'secrets.yaml')
INV = y('infra', 'identity', 'workloads.yaml')
DETS = {d['name'] for p in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml'))
        for d in yaml.safe_load(open(p, encoding='utf-8'))['detections']}
REPORTING = y('infra', 'response', 'reporting.yaml')
PLATFORMS = {'windows', 'rhel', 'aks', 'serverless', 'entra', 'azure', 'directory', 'model'}
errors = []

# (1) Persistence.
covered = set()
for p in REG.get('persistence') or []:
    pid = p.get('id')
    if (p.get('hunt') or {}).get('source') not in SOURCES:
        errors.append(f"{pid}: hunts in {(p.get('hunt') or {}).get('source')!r}, which Splunk does not collect")
    if p.get('remove_by') not in GROUPS:
        errors.append(f"{pid}: {p.get('remove_by')!r} is not a group the identity baseline defines")
    covered |= set(p.get('platforms') or [])
for plat in sorted(PLATFORMS - covered):
    errors.append(f'persistence: no class covers {plat}')
text = ' '.join(str(p.get('what', '')) for p in REG.get('persistence') or []).lower()
for need in ('application registrations', 'consent grants', 'federation trusts'):
    if need not in text:
        errors.append(f'persistence: identity-side footholds must include {need}')
rb = REG.get('rebuild') or {}
if len(rb.get('when') or []) < 3 or not rb.get('from') or 'maintenance window' not in str(rb.get('ot')):
    errors.append('rebuild: needs its criteria, its sources, and the control-system reflash in a maintenance window')

# (2) Rotation.
rot = REG.get('rotation') or {}
mech = rot.get('mechanisms') or {}
stages = rot.get('stages') or []
stage_of = {k: s['id'] for s in stages for k in s.get('kinds') or []}
for k, m in mech.items():
    if not os.path.isfile(os.path.join(ROOT, m.get('file', ''))):
        errors.append(f"rotation {k}: its mechanism {m.get('file')} does not exist")
    if not m.get('how') or not m.get('verify'):
        errors.append(f'rotation {k}: says how it rotates and how that is verified')
    if k not in stage_of:
        errors.append(f'rotation {k}: has no stage')
for k in sorted(set(stage_of) - set(mech)):
    errors.append(f'rotation stage kind {k}: has no mechanism')
methods = {s['rotation'] for s in SECRETS['secrets']} | {s['rotation'] for s in (SECRETS.get('cyberark') or {}).get('secrets') or []}
SECRET_KIND = {'rotator': 'rotator', 'pipeline': 'pipeline', 'owner': 'owner', 'renewal': 'certificate'}
for m in sorted(methods):
    if SECRET_KIND.get(m) not in mech:
        errors.append(f'rotation: the secrets register rotates by {m}, which no mechanism covers')
ACCOUNT_KIND = {'gmsa': 'gmsa', 'certificate': 'certificate', 'secret': 'cpm'}
for a in INV['service_accounts']['accounts']:
    if ACCOUNT_KIND.get(a['kind']) not in mech:
        errors.append(f"rotation: service account {a['name']} is a {a['kind']}, which no mechanism covers")
if stage_of and (stage_of.get('owner', 99) >= stage_of.get('certificate', 0) or any(v >= stage_of.get('krbtgt', 0) for k, v in stage_of.items() if k != 'krbtgt')):
    errors.append('rotation: consumers rotate before vault access, and the krbtgt key last')
for k in ('host', 'workload_identity', 'service_account', 'vault', 'person_account', 'tier0'):
    if not (rot.get('reach') or {}).get(k):
        errors.append(f'rotation: say what a compromised {k} could reach, since scope follows reach and not observed use')
if rot.get('verification_detection') not in DETS:
    errors.append('rotation: the verification detection must exist')

# (3) Closure.
cl = REG.get('closure') or {}
for v in ('vulnerability', 'misconfiguration', 'exposed-service', 'vendor-product'):
    x = (cl.get('vectors') or {}).get(v) or {}
    if not x.get('find_all') or not x.get('verify') or 'change record' in str(x.get('verify')):
        errors.append(f'closure {v}: says how every instance is found and how a rescan or test verifies it')
if 'change record' not in str(cl.get('not_verification')):
    errors.append('closure: a change record is not verification')
if 'compensating control' not in str(cl.get('no_fix')) or 'ranked' not in str(cl.get('no_fix')):
    errors.append('closure: a missing fix records its compensating control and a ranked backlog item')
steps = (REPORTING.get('vendor_coordination') or {}).get('steps') or []
if not steps or 'Exploited-Vulnerability Closure Verification' not in steps[-1]:
    errors.append('closure: the vendor coordination steps must close through Exploited-Vulnerability Closure Verification')

# (4) The gate.
if REG.get('close_gate') != ['persistence', 'rotation', 'closure']:
    errors.append('close_gate: an incident closes only after persistence, rotation, and closure')
fields = set(REG.get('record_fields') or [])
for r in REG.get('records') or []:
    if set(r) - fields:
        errors.append(f"record {r.get('incident')}: carries fields the register does not define")
    if not re.fullmatch(REG.get('incident_pattern', '$^'), str(r.get('incident'))):
        errors.append(f"record {r.get('incident')}: is not an incident record key")
    if r.get('closed') and not (r.get('persistence_hunted') and r.get('rotation_verified') and r.get('verified_by')):
        errors.append(f"record {r.get('incident')}: closed before all three parts were recorded")

# (5) The IRP.
sec5 = re.search(r'^## 5\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec5 = sec5.group(0) if sec5 else ''
for need in ('**Eradication.**', 'Traces to RS-3.4.1 to RS-3.4.3', 'cannot close'):
    if need not in sec5:
        errors.append(f'IRP Section 5 must hold {need!r}')

if errors:
    sys.exit('Eradication check failed:\n  ' + '\n  '.join(errors))
print(f"Eradication: {len(REG['persistence'])} persistence classes over {len(covered)} platforms, {len(mech)} rotation mechanisms "
      f"in {len(stages)} stages, {len(cl['vectors'])} entry vectors, and the close gate in IRP Section 5")
