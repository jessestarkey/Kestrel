"""Check the actions KESTREL's detections take before an analyst reads a finding. DE-3.1.4,
and the incident records those actions open, RS-2.1.1 to RS-2.1.3.

The rules:
  (1) The actions allowed before an analyst are only enrichment, ticketing, declaration,
      tagging, suppression, and notification. Each names an IRP Section 5 row, word for word,
      whose disruption is None and which runs unattended.
  (2) No action held for after an analyst is also allowed before one.
  (3) Every severity routing.yaml defines selects exactly one playbook. Every playbook
      takes only allowed actions, with a SOAR severity and a sensitivity SOAR knows.
  (4) Fleet and ground segment detections are human only: the ot index is listed, and
      every listed file exists.
  (5) The rendered correlation searches match this file. A human-only detection sends
      nothing to SOAR, and every other detection sends its finding to the named server
      with the label its severity selects.
  (6) Incident records. Every playbook that declares enriches first, and the urgent one
      declares. declare_when, the record fields, and the discovered time are set. Every
      enrichment field names its source and what happens when the source has no value,
      and an empty owner opens an inventory defect. Jira Service Management is the sync
      master, every platform closes with the record, Defender for Cloud follows
      threat-protection.yaml's state_sync, and grouping uses routing.yaml's windows.
  (7) The AI summary. DE-3.1.6. ai_triage names an approved use case with an assistant
      scope, a prompt the prompt inventory holds for that use case, the prompt file, and
      the service, which exists. Every playbook that summarizes does so after it opens the
      triage request, and the low playbook does not summarize. The scope covers only
      summarizing, correlating, and recommending. A scope in use needs a certified
      use-case record that names the use case.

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
ALLOWED = {'enrich', 'ticket', 'declare', 'tag', 'suppress', 'notify', 'summarize'}
errors = []

# The IRP Section 5 table: action, disruption, how it runs.
sec5 = IRP.split('## 5. Containment Authorities', 1)[-1].split('\n## ', 1)[0]
rows = {m.group(1).strip(): (m.group(2).strip(), m.group(3).strip())
        for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', sec5, re.M)}

# (1) Allowed actions.
before = A.get('before_analyst') or {}
for name, act in before.items():
    if name not in ALLOWED:
        errors.append(f'{name}: only enrichment, ticketing, declaration, tagging, suppression, notification, and the AI summary may run before an analyst')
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

# (6) Incident records.
inc = A.get('incidents') or {}
pbs = A.get('playbooks') or {}
for label, pb in pbs.items():
    acts = pb.get('actions') or []
    if 'declare' in acts and ('enrich' not in acts or acts.index('enrich') > acts.index('declare')):
        errors.append(f'{label}: declares an incident before enriching it, so the record opens without its context')
if not any('declare' in (pb.get('actions') or []) for pb in pbs.values() if 'critical' in (pb.get('severities') or [])):
    errors.append('the playbook for critical findings does not declare incidents')
if not inc.get('declare_when') or not inc.get('queue'):
    errors.append('incidents: names no declaration criteria or queue')
if 'discovered' not in (inc.get('record_fields') or []):
    errors.append('incidents: the record does not carry its discovered time')
enr = inc.get('enrichment') or {}
for f in ('owner', 'team', 'mission_criticality', 'containment_disposition', 'prior_incidents', 'recent_changes'):
    if f not in enr:
        errors.append(f'incidents: enrichment does not add {f}')
for f, e in enr.items():
    if not (e or {}).get('source') or not (e or {}).get('on_missing'):
        errors.append(f'incidents: enrichment field {f} names no source, or nothing for a missing value')
if 'inventory defect' not in str((enr.get('owner') or {}).get('on_missing', '')):
    errors.append('incidents: an asset with no owner must open an inventory defect')
sync = inc.get('sync') or {}
if sync.get('master') != 'Jira Service Management':
    errors.append('incidents: Jira Service Management must be the sync master')
for name, p in (sync.get('platforms') or {}).items():
    if p.get('closes_with_record') is not True or p.get('direction') not in ('two-way', 'manual') or not p.get('how'):
        errors.append(f'incidents: {name} does not close with the record, two-way or by a manual step')
tp = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'response', 'threat-protection.yaml'), encoding='utf-8'))
if 'threat-protection.yaml' not in str((sync.get('platforms') or {}).get('defender-for-cloud', {}).get('how')) or not tp['binding'].get('state_sync'):
    errors.append('incidents: Defender for Cloud must sync through the state_sync in threat-protection.yaml')
grp = inc.get('grouping') or {}
if not grp.get('entity_keys') or 'routing.yaml' not in str(grp.get('window')) or not all(R['severities'][s].get('suppress') for s in R['severities']):
    errors.append("incidents: grouping needs entity keys and routing.yaml's window for every severity")

# (7) The AI summary in the triage path.
ai = A.get('ai_triage') or {}
uc = next((u for u in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'use-cases.yaml'), encoding='utf-8'))['use_cases']
           if u['id'] == ai.get('use_case')), None)
if not uc or uc.get('status') != 'approved' or not uc.get('assistant'):
    errors.append(f"ai_triage: {ai.get('use_case')} is not an approved use case with an assistant scope")
prompts = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'prompts', 'register.yaml'), encoding='utf-8'))['prompts']
if not any(p['id'] == ai.get('prompt') and p['use_case'] == ai.get('use_case') and p.get('file') == ai.get('prompt_file') for p in prompts):
    errors.append(f"ai_triage: prompt {ai.get('prompt')} is not in the prompt inventory for {ai.get('use_case')} with file {ai.get('prompt_file')}")
if not ai.get('service') or not os.path.exists(os.path.join(ROOT, ai['service'])):
    errors.append('ai_triage: names no service, or one that does not exist')
if set(ai.get('scope') or {}) != {'summarize', 'correlate', 'recommend'}:
    errors.append('ai_triage: the scope covers summarizing, correlating, and recommending, and nothing else')
for label, pb in pbs.items():
    acts = pb.get('actions') or []
    if 'summarize' not in acts:
        continue
    after = ai.get('after', 'ticket')
    if after not in acts or acts.index(after) > acts.index('summarize'):
        errors.append(f'{label}: summarizes before it opens the triage request, so the note has nowhere to land')
    if 'low' in (pb.get('severities') or []):
        errors.append(f'{label}: summarizes low findings, which are reviewed in bulk')
if uc and (uc.get('assistant') or {}).get('in_use'):
    cert = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'certification.yaml'), encoding='utf-8'))
    if not any(uc['id'] in ((c.get('candidate') or {}).get('use_cases') or []) and c.get('status') == 'certified' for c in cert.get('candidates') or []):
        errors.append(f"ai_triage: {uc['id']} is in use with no certified use-case record")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(before)} actions allowed before an analyst, {len(label_of)} severities each with one playbook, every rendered detection consistent, '
      f'and incident records enriched with {len(enr)} fields and synced with {len(sync.get("platforms") or {})} platforms')
