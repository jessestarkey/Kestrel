"""Check KESTREL's side of the enterprise cross domain solution. NE-2.10.1 to NE-2.10.6.

The rules:
  (1) The provider is in the provider register with a current authorization, and the
      interconnection agreement covers the same flows and rules as this register.
  (2) The solution names its product, its Baseline List entry, its Raise the Bar and
      laboratory assessment results, and when KESTREL's requirement was registered. Each
      fact only the provider can confirm has a delivery record.
  (3) Both directions have a request workflow whose approver is not a requester role.
      Low to high needs Certification to Field first, and no one approves their own
      request.
  (4) Every release rule is a narrow allow-list on one low-to-high source and destination
      pair, keyed on verified type identifiers the gateway's inspection recognizes, with a
      marking, a size limit, and Certification to Field. No rule releases high to low.
  (5) The gateway's checks name their module, the spillage markings, and a dirty word list
      that exists.
  (6) The audit source is in sources.yaml with the register's sourcetypes, every named
      detection exists, and the review is weekly.
  (7) The provider's accreditation outlasts the clock, KESTREL's own reassessment is
      annual and due within 15 months, and the gateway's subnet is reached only by the
      agreement's rules (SC-7(22)).
  (8) The file transfer paths carry both flows.

Run from the repository root: python infra/transfer/check_cds.py [cds.yaml]
"""
import datetime, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
load = lambda *p: yaml.safe_load(open(os.path.join(*p), encoding='utf-8'))
cds = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'cds.yaml'), encoding='utf-8'))
# The test points these at edited copies.
rulebase = yaml.safe_load(open(os.environ.get('CDS_RULEBASE') or os.path.join(ROOT, 'infra', 'network', 'rulebase.yaml'), encoding='utf-8'))
providers = load(ROOT, 'tools', 'inherited', 'providers.yaml')
agreements = load(ROOT, 'tools', 'interconnections', 'agreements.yaml')
sources = load(ROOT, 'infra', 'splunk', 'sources.yaml')['sources']
paths = load(HERE, 'paths.yaml')['paths']
detections = {d['name'] for f in glob.glob(os.path.join(ROOT, 'infra', 'splunk', 'detections', '*.yaml')) for d in load(f)['detections']}
inspect_code = open(os.path.join(ROOT, (cds.get('filters') or {}).get('gateway', {}).get('module', '-')), encoding='utf-8').read() \
    if os.path.isfile(os.path.join(ROOT, (cds.get('filters') or {}).get('gateway', {}).get('module', '-'))) else ''
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []


def date(v):
    try:
        return datetime.date.fromisoformat(str(v))
    except ValueError:
        return None


# (1) Provider and agreement.
prov = (providers.get('providers') or providers).get(cds.get('provider')) or {}
if not prov or prov.get('status') != 'current':
    errors.append(f"provider {cds.get('provider')!r} is not a current entry in the provider register")
agr = next((a for a in (agreements.get('agreements') or agreements).values() if isinstance(a, dict) and a.get('number') == cds.get('agreement')), None)
if not agr:
    errors.append(f"agreement {cds.get('agreement')} is not in the interconnection register")
elif sorted(agr.get('flows') or []) != sorted(cds.get('flows') or []):
    errors.append(f"the agreement covers flows {agr.get('flows')}, not {cds.get('flows')}")

# (2) The solution.
sol = cds.get('solution') or {}
for f in ('product', 'baseline_list', 'raise_the_bar', 'lab_based_security_assessment', 'requirement_registered', 'configuration'):
    if not str(sol.get(f) or '').strip():
        errors.append(f'the solution names no {f}')
for c in sol.get('confirmations') or []:
    if not os.path.isfile(os.path.join(ROOT, str(c.get('record')))):
        errors.append(f"{c.get('fact')}: its delivery record {c.get('record')} does not exist")
if not any('Baseline List' in str(c.get('fact')) for c in sol.get('confirmations') or []):
    errors.append('the Baseline List entry must be confirmed by the provider')

# (3) Requests.
req = cds.get('requests') or {}
dirs = req.get('directions') or {}
if set(dirs) != {'low-to-high', 'high-to-low'}:
    errors.append('the request workflow covers both directions')
for name, d in dirs.items():
    if not d.get('approver') or d.get('approver') in (d.get('requester_roles') or []):
        errors.append(f'{name}: its approver must be named and must not be a requester role')
    if not d.get('prerequisite'):
        errors.append(f'{name}: names no prerequisite before a request is approved')
if 'Certification to Field' not in str((dirs.get('low-to-high') or {}).get('prerequisite')):
    errors.append('low to high needs Certification to Field before a request is approved')
if req.get('self_approval') is not False:
    errors.append('no one may approve their own transfer request')

# (4) Release rules.
rules = cds.get('release_rules') or []
ids = [r.get('id') for r in rules]
for i in sorted({i for i in ids if ids.count(i) > 1}):
    errors.append(f'{i}: two release rules share the id')
low = dirs.get('low-to-high') or {}
for r in rules:
    rid = r.get('id', '?')
    if not re.fullmatch(r'CDS-R\d{2}', str(rid)):
        errors.append(f'{rid}: a release rule id is CDS-R and two digits')
    if r.get('flow') != 'F12' or r.get('destination') != low.get('destination') or r.get('source') != low.get('source'):
        errors.append(f'{rid}: an automatic release is low to high only, on the one named source and destination pair')
    for t in r.get('types') or []:
        if not t.get('identifier') or f"'{t.get('name')}'" not in inspect_code:
            errors.append(f"{rid}: type {t.get('name')!r} needs an identifier the gateway's inspection recognizes")
    if not r.get('types'):
        errors.append(f'{rid}: names no verified type')
    if not r.get('marking') or not isinstance(r.get('max_size_mb'), int) or not r.get('structure'):
        errors.append(f'{rid}: needs a marking, a size limit, and a structure')
    if 'certification-to-field-approval' not in (r.get('requires') or []):
        errors.append(f'{rid}: releases nothing without Certification to Field')
if cds.get('automated_high_to_low') is not False:
    errors.append('no rule may release high to low without a person')

# (5) The gateway's checks.
gw = (cds.get('filters') or {}).get('gateway') or {}
if not inspect_code:
    errors.append(f"the gateway's inspection module {gw.get('module')} does not exist")
if not {'SECRET', 'TOP SECRET'} <= set(gw.get('spillage_markings') or []):
    errors.append('the gateway quarantines SECRET and TOP SECRET markings as possible spills')
words = os.path.join(ROOT, str(gw.get('dirty_words')))
if not os.path.isfile(words) or not (yaml.safe_load(open(words, encoding='utf-8')) or {}).get('words'):
    errors.append(f"the dirty word list {gw.get('dirty_words')} is missing or empty")
if set(gw.get('outcomes') or []) != {'release', 'strip', 'quarantine', 'block'}:
    errors.append('the gateway decides release, strip, quarantine, or block')
if not (cds.get('filters') or {}).get('inherited'):
    errors.append("the guard's inherited filters are not named")

# (6) Audit.
aud = cds.get('audit') or {}
src = next((s for s in sources if s['id'] == aud.get('source')), None)
sts = (src or {}).get('parser', {}).get('sourcetype')
if not src or sorted(sts if isinstance(sts, list) else [sts]) != sorted(aud.get('sourcetypes') or []):
    errors.append(f"the audit source {aud.get('source')} is not in sources.yaml with the register's sourcetypes")
for d in aud.get('detections') or []:
    if d not in detections:
        errors.append(f'detection {d!r} does not exist')
if (aud.get('review') or {}).get('cadence') != 'Weekly':
    errors.append('the Security Team reviews the transfer logs weekly')

# (7) Accreditation and the gateway's subnet.
acc = cds.get('accreditation') or {}
exp = date(prov.get('expires'))
if not exp or exp < clock:
    errors.append(f"the provider's accreditation expired on {prov.get('expires')}")
ka = acc.get('kestrel_reassessment') or {}
due = date(ka.get('first_due'))
if ka.get('cadence') != 'Periodic (Annual)' or not due or due < clock or (due - clock).days > 456:
    errors.append("KESTREL's own reassessment is annual, with its next one due within 15 months")
subnet = acc.get('subnet')
if subnet not in (rulebase.get('addresses') or {}):
    errors.append(f'the gateway subnet {subnet} is not in the rule base')
reach = sorted(r['name'] for r in rulebase.get('rules') or [] if subnet in (r.get('source') or []) + (r.get('destination') or []))
if reach != sorted(acc.get('rules') or []):
    errors.append(f'rules {reach} reach the gateway subnet, but the register allows only {sorted(acc.get("rules") or [])}')
if agr and sorted(agr.get('rules') or []) != sorted(acc.get('rules') or []):
    errors.append("the gateway's rules differ from the interconnection agreement's")

# (8) The transfer paths.
for flow in cds.get('flows') or []:
    if not any(p.get('flow') == flow for p in paths):
        errors.append(f'the file transfer paths carry no {flow}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{sol['product']} through {cds['agreement']}: {len(rules)} low-to-high release rules, both directions under request approval, "
      f"{len(aud.get('detections') or [])} audit detections, and the gateway subnet reached by {len(reach)} rules")
