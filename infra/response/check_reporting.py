"""Check KESTREL's incident reporting register. RS-1.6.1 to RS-1.6.4, under IRP Section 3.

The rules:
  (1) Obligations. The register holds one entry for each row of IRP Section 3's table, with
      the same obligation, trigger, deadline, and reporter, and no entry the table lacks.
  (2) Each obligation names a trigger reporting.py knows, an approver, a template, and a
      channel. A deadline in hours is measured from discovery, or from an earlier
      obligation the register holds.
  (3) Parties. A partner notice names the agreements it rests on, and each promises notice
      within the same 24 hours. The DC3 obligation rests on DFARS 252.204-7012, flowed down
      with its 72 hours, and the performer's agreement tells KESTREL sooner. A vendor
      obligation rests on clauses the library holds. Every delivery cited exists.
  (4) Disclosure. A vendor, a partner nation, and the press each have rules cleared in
      advance, and IRP Section 3 names the same spokesperson.
  (5) Vendor coordination. The steps reach closure verification and the supplier register,
      the record carries a committed patch date, and every record names a known supplier
      and an incident record.
  (6) Sharing. Incident context is shared only on stated criteria, after the ISSM's
      release determination recorded on the incident record. The handling rules mark
      everything CUI, strip personal information and partner data, and never carry
      anything classified. Every party the SIP names for this outcome is a partner, each
      with a direction, a channel, what it shares and receives, flows the System
      Description holds, agreements and deliveries that exist, and, for a source of
      indicators, its threat intelligence source. No ISAC is joined here, and IRP
      Section 3 describes the sharing.

Run from the repository root:
    python infra/response/check_reporting.py [reporting] [irp]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import reporting  # noqa: E402

args = sys.argv[1:] + [None] * 2
R = yaml.safe_load(open(args[0] or os.path.join(HERE, 'reporting.yaml'), encoding='utf-8'))
IRP = open(args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read().replace('\r\n', '\n')


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


AGR = y('tools', 'interconnections', 'agreements.yaml')['agreements']
CL = y('tools', 'contracts', 'clauses.yaml')['clauses']
SUP = y('tools', 'suppliers', 'suppliers.yaml')['suppliers']
TI = {s['id'] for s in y('tools', 'risk', 'threat-intel.yaml')['sources']}
FLOWS = set(re.findall(r'^\| (F\d+) \|', open(os.path.join(ROOT, 'docs', '01-system-description.md'), encoding='utf-8').read(), re.M))
# The outside parties the SIP names for Incident Reporting and External Communications, by
# the partner each becomes.
PARTIES = {'cssp', 'dod-intelligence', 'dc3-dibcs', 'partner-nations', 'privacy-office'}
errors = []

sec3 = re.search(r'^## 3\. .*?(?=^## |\Z)', IRP, re.S | re.M)
sec3 = sec3.group(0) if sec3 else ''
table = sec3.split('\n\n**', 1)[0]
rows = [tuple(c.strip() for c in m.groups()) for m in re.finditer(r'^\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|([^|]+)\|\s*$', table, re.M)]
rows = [r for r in rows if r[0] != 'Obligation' and not set(r[0]) <= {'-'}]
obl = R.get('obligations') or []

# (1) The table.
have = {(o.get('obligation'), o.get('trigger_text'), o.get('deadline_text'), o.get('reports')) for o in obl}
want = {r[:4] for r in rows}
for r in sorted(want - have):
    errors.append(f'IRP Section 3 row {r[0]} ({r[1]}) has no matching obligation, or one whose deadline or reporter differs')
for r in sorted(have - want, key=str):
    errors.append(f'obligation {r[0]} ({r[1]}) is not a row of IRP Section 3')

# (2) Each obligation.
names = {o.get('obligation') for o in obl}
for o in obl:
    n = f"{o.get('obligation')} ({o.get('trigger')})"
    if o.get('trigger') not in reporting.TRIGGERS:
        errors.append(f'{n}: trigger is not one reporting.py knows')
    for f in ('approves', 'template', 'channel', 'authority'):
        if not o.get(f):
            errors.append(f'{n}: names no {f}')
    h = o.get('deadline_hours')
    if h is not None and not (isinstance(h, (int, dict))):
        errors.append(f'{n}: a deadline is a number of hours from discovery')
    if o.get('after') and o['after'] not in names:
        errors.append(f"{n}: measured after {o['after']}, which is no obligation here")
    if o.get('delivery') and not os.path.exists(os.path.join(ROOT, o['delivery'])):
        errors.append(f"{n}: its delivery record {o['delivery']} is missing")

# (3) Parties.
for o in obl:
    if o.get('trigger') == 'partner-data':
        if not o.get('agreements'):
            errors.append('Partner nations: names no agreement')
        for a in o.get('agreements') or []:
            if a not in AGR or '24 hours' not in str(AGR[a].get('notification')) or o.get('deadline_hours') != 24:
                errors.append(f'Partner nations: agreement {a} is missing or does not promise notice within the same 24 hours')
    if o.get('trigger') == 'performer-laptop':
        c = CL.get('DFARS 252.204-7012') or {}
        if o.get('authority') != 'DFARS 252.204-7012' or not c.get('flowdown') or '72 hours' not in str(c.get('note')) or o.get('deadline_hours') != 72:
            errors.append('DC3: rests on DFARS 252.204-7012, flowed down with its 72 hours')
        if 'one hour' not in str(AGR.get('performer', {}).get('notification')) or o.get('kestrel_told_hours') != 1:
            errors.append("DC3: the performer's agreement must tell KESTREL within one hour")
    if o.get('trigger') == 'vendor-product':
        for k in re.findall(r'KC-\d+', str(o.get('authority'))):
            if k not in CL:
                errors.append(f'Vendor: cites {k}, which the clause library does not hold')

# (4) Disclosure.
aud = {d.get('audience') for d in R.get('disclosure') or []}
for a in ('A vendor', 'A partner nation', 'The press or the public'):
    if a not in aud:
        errors.append(f'disclosure: no rules for {a.lower()}')
for d in R.get('disclosure') or []:
    if not d.get('cleared_by') or not d.get('never'):
        errors.append(f"disclosure: {d.get('audience')} needs who clears it and what it never learns")
if f"Only the {R.get('spokesperson')} speaks for KESTREL" not in sec3:
    errors.append('IRP Section 3 must name the same spokesperson')

# (5) Vendor coordination.
vc = R.get('vendor_coordination') or {}
steps = ' '.join(vc.get('steps') or [])
if 'Exploited-Vulnerability Closure Verification' not in steps or 'supplier register' not in steps:
    errors.append('vendor coordination: closes through closure verification and a supplier finding')
for f in ('supplier', 'patch_commitment', 'commitment_date', 'indicators_shared'):
    if f not in (vc.get('record_fields') or []):
        errors.append(f'vendor coordination: the record must carry {f}')
for rec in vc.get('records') or []:
    if rec.get('supplier') not in SUP or not re.fullmatch(r'INC-\d{4}-\d{4}', str(rec.get('incident'))):
        errors.append(f"vendor coordination: a record names unknown supplier {rec.get('supplier')} or no incident record")
    if not rec.get('commitment_date'):
        errors.append(f"vendor coordination: the record for {rec.get('supplier')} has no committed date")

# (6) Sharing.
sh = R.get('sharing') or {}
if not sh.get('criteria'):
    errors.append('sharing: states no criteria for sharing during an incident')
rel = sh.get('release') or {}
if rel.get('determined_by') != 'The ISSM' or 'before anything leaves' not in str(rel.get('recorded_on')):
    errors.append("sharing: the ISSM's release determination is recorded on the incident record before anything leaves")
hd = sh.get('handling') or {}
if hd.get('marking') != 'CUI' or not str(hd.get('never')).startswith('Anything classified'):
    errors.append('sharing: everything shared is marked CUI, and nothing classified is ever shared')
for s in ('Personal information', 'Partner nation data', 'KESTREL host and account names'):
    if s not in (hd.get('strip') or []):
        errors.append(f'sharing: the handling rules must strip {s.lower()}')
seen = set()
for p in sh.get('partners') or []:
    pid = p.get('id', '?')
    if pid in seen:
        errors.append(f'sharing: two partners share the id {pid}')
    seen.add(pid)
    if p.get('direction') not in ('outbound', 'inbound', 'both'):
        errors.append(f'sharing {pid}: direction is outbound, inbound, or both')
    for f in ('name', 'when', 'channel', 'shares', 'receives'):
        if not p.get(f):
            errors.append(f'sharing {pid}: names no {f}')
    for f in p.get('flows') or []:
        if f not in FLOWS:
            errors.append(f"sharing {pid}: flow {f} is not in the System Description's flow table")
    for a in p.get('agreements') or []:
        if a not in AGR:
            errors.append(f'sharing {pid}: agreement {a} is not in the interconnection register')
    if p.get('threat_intel_source') and p['threat_intel_source'] not in TI:
        errors.append(f"sharing {pid}: names the threat intelligence source {p['threat_intel_source']}, which threat-intel.yaml lacks")
    if pid in ('cssp', 'dod-intelligence', 'dc3-dibcs') and not p.get('threat_intel_source'):
        errors.append(f'sharing {pid}: sends indicators, so it names the threat intelligence source that vets them')
    if p.get('delivery') and not os.path.exists(os.path.join(ROOT, p['delivery'])):
        errors.append(f"sharing {pid}: its delivery record {p['delivery']} is missing")
for pid in sorted(PARTIES - seen):
    errors.append(f'sharing: the SIP names {pid} as a party, and no partner entry holds it')
if sh.get('isac') != 'none':
    errors.append('sharing: no ISAC is joined until Inter-Org/ISAC Indicator Sharing Participation decides membership')
para = re.search(r'^\*\*Sharing during an active incident\.\*\* \*Traces to RS-1\.6\.4\.\*.*$', sec3, re.M)
if not para or 'release determination' not in para.group(0):
    errors.append("IRP Section 3 must describe sharing during an active incident and the ISSM's release determination")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(obl)} reporting obligations match IRP Section 3, {len(aud)} disclosure audiences, '
      f"{len(vc.get('records') or [])} vendor coordination records, and {len(seen)} correlation partners")
