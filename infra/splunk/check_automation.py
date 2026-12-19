"""Check the actions KESTREL's detections take before an analyst reads a finding. DE-3.1.4.

The rules:
  (1) The actions allowed before an analyst are only enrichment, ticketing, tagging,
      suppression, and notification. Each names an IRP Section 5 row, word for word,
      whose disruption is None and which runs unattended.
  (2) No action held for after an analyst is also allowed before one.
  (3) Every severity routing.yaml defines selects exactly one playbook. Every playbook
      takes only allowed actions, with a SOAR severity and a sensitivity SOAR knows.
  (4) Fleet and ground segment detections are human only: the ot index is listed, and
      every listed file exists.
  (5) The rendered correlation searches match this file. A human-only detection sends
      nothing to SOAR, and every other detection sends its finding to the named server
      with the label its severity selects.

Run from the repository root:
    python infra/splunk/check_automation.py [automation] [routing] [detections-dir] [savedsearches] [irp]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = sys.argv[1:] + [None] * 5
A = yaml.safe_load(open(args[0] or os.path.join(HERE, 'automation.yaml'), encoding='utf-8'))
R = yaml.safe_load(open(args[1] or os.path.join(HERE, 'routing.yaml'), encoding='utf-8'))
DET = args[2] or os.path.join(HERE, 'detections')
CONF = open(args[3] or os.path.join(HERE, 'apps', 'kestrel_detections', 'default', 'savedsearches.conf'), encoding='utf-8').read()
IRP = open(args[4] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read()
ALLOWED = {'enrich', 'ticket', 'tag', 'suppress', 'notify'}
errors = []

# The IRP Section 5 table: action, disruption, how it runs.
sec5 = IRP.split('## 5. Containment Authorities', 1)[-1].split('\n## ', 1)[0]
rows = {m.group(1).strip(): (m.group(2).strip(), m.group(3).strip())
        for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5, re.M)}

# (1) Allowed actions.
before = A.get('before_analyst') or {}
for name, act in before.items():
    if name not in ALLOWED:
        errors.append(f'{name}: only enrichment, ticketing, tagging, suppression, and notification may run before an analyst')
    row = rows.get(act.get('irp_row', ''))
    if not row:
        errors.append(f"{name}: names no IRP Section 5 row, or one the IRP does not list: {act.get('irp_row')!r}")
    elif row != ('None', 'Unattended'):
        errors.append(f"{name}: runs under a row whose disruption is {row[0]} and which runs {row[1]}, not None and Unattended")
    if not act.get('does'):
        errors.append(f'{name}: says nothing about what it does')

# (2) Held actions.
for name in A.get('after_analyst') or {}:
    if name in before:
        errors.append(f'{name}: is both held for an analyst and allowed before one')

# (3) Playbooks.
label_of = {}
for label, pb in (A.get('playbooks') or {}).items():
    for sev in pb.get('severities') or []:
        if sev in label_of:
            errors.append(f'severity {sev}: selects two playbooks, {label_of[sev]} and {label}')
        label_of[sev] = label
    for act in pb.get('actions') or []:
        if act not in before:
            errors.append(f'{label}: takes {act}, which is not allowed before an analyst')
    if pb.get('soar_severity') not in ('high', 'medium', 'low'):
        errors.append(f"{label}: SOAR severity {pb.get('soar_severity')!r} is not high, medium, or low")
for sev in R['severities']:
    if sev not in label_of:
        errors.append(f'severity {sev}: selects no playbook')
soar = A.get('soar') or {}
if soar.get('sensitivity') not in ('white', 'green', 'amber', 'red'):
    errors.append(f"the SOAR sensitivity {soar.get('sensitivity')!r} is not one SOAR knows")

# (4) Human-only detections.
ho = A.get('human_only') or {}
if 'ot' not in (ho.get('indexes') or []):
    errors.append('the ot index must be human only, since fleet and ground segment systems are safety-critical')
for f in ho.get('files') or []:
    if not os.path.exists(os.path.join(DET, f)):
        errors.append(f'human_only names {f}, which is not a detection file')
if not ho.get('reason'):
    errors.append('human_only gives no reason')

# (5) The rendered searches.
stanzas = {m.group(1): m.group(2) for m in re.finditer(r'^\[KESTREL - ([^\]]+)\]\n(.*?)(?=^\[|\Z)', CONF, re.M | re.S)}
act = soar.get('action', 'sendtophantom')
for path in sorted(glob.glob(os.path.join(DET, '*.yaml'))):
    for d in yaml.safe_load(open(path, encoding='utf-8'))['detections']:
        body = stanzas.get(d['name'])
        if body is None:
            errors.append(f"{d['name']}: is not rendered; run python infra/splunk/render.py")
            continue
        text = d['search'] + ' ' + d.get('drilldown', {}).get('search', '')
        human = os.path.basename(path) in (ho.get('files') or []) or bool(
            set(re.findall(r'\bindex=([A-Za-z0-9_]+)', text)) & set(ho.get('indexes') or []))
        sent = f'action.{act} = 1' in body
        if human and sent:
            errors.append(f"{d['name']}: watches fleet or ground segment systems, so it must send nothing to SOAR")
        if not human:
            want = label_of.get(d['severity'])
            if not sent:
                errors.append(f"{d['name']}: sends its finding to no SOAR playbook")
            elif f'action.{act}.param.label = {want}\n' not in body or f"action.{act}.param.phantom_server = {soar.get('server')}\n" not in body:
                errors.append(f"{d['name']}: is not sent to {soar.get('server')} with the label {want} its severity selects")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(before)} actions allowed before an analyst, {len(label_of)} severities each with one playbook, every rendered detection consistent')
