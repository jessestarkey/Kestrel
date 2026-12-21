"""Check the network and OT anomaly triage workflow. DE-1.7.3.

The rules:
  (1) Every detection file exists, names a scope with an adjudicator, and the on-premises
      sensors' detections are among them.
  (2) The CSSP triages first, under a Triage function its agreement holds, within a stated
      time, and its delivery exists.
  (3) Each adjudicator belongs to a performer team the SIP assigns work to, and is reached
      through a stated path. The ground segment's adjudicator is reached through the fleet
      operations watch.
  (4) Every sensor register behind a detection has an evidence item saved at triage, with
      how long its source holds it.
  (5) The promotion rules are IRP Section 2's, word for word, and the IRP names this file.
  (6) A promoted ground segment anomaly is contained under the fleet containment record.

Run from the repository root: python infra/response/check_anomaly_triage.py [anomaly-triage.yaml]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'anomaly-triage.yaml'), encoding='utf-8'))
agreement = load('tools', 'cssp', 'agreement.yaml')
deps = json.load(open(os.path.join(ROOT, 'docs', '04-sip', 'dependencies.json'), encoding='utf-8'))
TEAMS = {re.split(r',| \(', o['team'])[0] for o in deps['outcomes']}
sensors = load('infra', 'network', 'sensors.yaml')
irp = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')
irp2 = irp.split('## 2. Incident Classification')[-1].split('\n## ')[0]
exists = lambda p: bool(p) and os.path.exists(os.path.join(ROOT, p))
errors = []

# (1) Detections and scopes.
adj = reg.get('adjudicators') or {}
files = [d.get('file') for d in reg.get('detections') or []]
for d in reg.get('detections') or []:
    if not exists(d.get('file')):
        errors.append(f"{d.get('file')}: the detection file does not exist")
    if d.get('scope') not in adj:
        errors.append(f"{d.get('file')}: its scope {d.get('scope')} has no adjudicator")
if (sensors.get('detection') or {}).get('detections') not in files:
    errors.append("the on-premises sensors' detections are not covered by this workflow")

# (2) The CSSP's first triage.
ft = reg.get('first_triage') or {}
if ft.get('by') != 'The CSSP' or not any(f['function'] == 'Triage' for f in agreement['division']):
    errors.append("the CSSP triages first, under its agreement's Triage function")
if not isinstance(ft.get('within_minutes'), int) or not exists(ft.get('delivery')):
    errors.append("first triage states its time, and the CSSP's delivery exists")

# (3) Adjudicators.
for scope, a in adj.items():
    if a.get('team') not in TEAMS:
        errors.append(f"{scope}: adjudicated by {a.get('team')}, which is not a performer team")
    if not a.get('who') or not a.get('reached_through'):
        errors.append(f'{scope}: names who adjudicates and how they are reached')
if 'fleet operations watch' not in str((adj.get('ground_segment') or {}).get('reached_through')):
    errors.append('ground_segment: the adjudicator is reached through the fleet operations watch')

# (4) Evidence at triage.
ev = {e.get('register'): e for e in reg.get('evidence_at_triage') or []}
for r in ('infra/network/sensors.yaml', 'infra/network/ot-sensors.yaml', 'infra/network/threat-prevention.yaml'):
    e = ev.get(r)
    if not e or not e.get('item') or not e.get('held_for'):
        errors.append(f'{r}: no evidence saved at triage, or no statement of how long its source holds it')
for r in ev:
    if not exists(r):
        errors.append(f'{r}: the sensor register does not exist')

# (5) Promotion rules and the IRP.
promo = reg.get('promotion') or []
irp_rules = re.findall(r'^- (.+)$', irp2.split('**Network and OT anomalies.**')[-1].split('\n\n**')[0], re.M)
if not promo or promo != irp_rules:
    errors.append('the promotion rules differ from IRP Section 2')
if 'anomaly-triage.yaml' not in irp2:
    errors.append('IRP Section 2 does not name this file')

# (6) Escalation.
if not exists((reg.get('escalation') or {}).get('ot_containment')):
    errors.append('escalation: the fleet containment record does not exist')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(files)} detection files triaged by the CSSP, {len(adj)} adjudicator scopes, {len(ev)} evidence sources saved at triage, and {len(promo)} promotion rules')
