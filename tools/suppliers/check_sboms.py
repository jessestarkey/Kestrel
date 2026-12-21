"""Check the vendor SBOM intake register. AP-2.12.1 to AP-2.12.3.

The rules:
  (1) Every executed contract that carries the software clause set delivers at least one
      product in the register, or names the reason it delivers none. Every product names
      a supplier in the supplier register and a contract that supplier holds.
  (2) Every fielded third-party application record is a product, and every product is
      one. Products without a record are listed under pending_records with their version.
  (3) A product with status sbom names an accepted intake record for the version it
      fields. A gap names a supplier register finding against its supplier and the
      tightened monitoring. A request is due after the demo clock, since an overdue one
      is a finding. Fleet equipment follows DI-3.5.
  (4) Every intake record has a unique SBI-NNNN ID, a product in the register, a format
      the criteria accept, and a received date no later than the clock. A rejected record
      gives its reasons, and an accepted one its component count.
  (5) Every VEX record and supplier action names a product with an accepted SBOM.
      Supplier actions name the VULN ticket and a material tier.
  (6) Dependency-Track's vendor-intake account may only upload, read, and record
      analyses, from the supplier deliveries project's protected branch. The intake
      template uses that account, runs both intake scripts, and tags each project
      fielded and vendor, which the ticket rule for fielded projects reads.
  (7) ASP Section 3 and SCRM Plan Section 3 name this register.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python tools/suppliers/check_sboms.py [root]
"""
import datetime as dt, json, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()  # noqa: E731
load = lambda *p: yaml.safe_load(read(*p))  # noqa: E731
reg = load('tools', 'suppliers', 'sboms.yaml')
suppliers = load('tools', 'suppliers', 'suppliers.yaml')['suppliers']
contracts = load('tools', 'contracts', 'contracts.yaml')['contracts']
inv = load('infra', 'inventory', 'applications.yaml')['applications']
clock = dt.date.fromisoformat(json.loads(read('tools', 'clock.json'))['as_of'])
errors = []
PENDING = 'DATE-PENDING'


def as_date(v):
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


products = {**(reg.get('products') or {}), **(reg.get('pending_records') or {})}
intakes = reg.get('intakes') or []
by_id = {i.get('id'): i for i in intakes}

# (1) Contracts.
named = {p.get('contract') for p in products.values()}
for cid, c in contracts.items():
    if c.get('executed') and 'software' in (c.get('carries') or []) and cid not in named and cid not in (reg.get('other_contracts') or {}):
        errors.append(f'{cid}: carries the software clause set and delivers no product in the register')
for k, p in products.items():
    s = p.get('supplier')
    if s != 'open-source' and s not in suppliers:
        errors.append(f'{k}: names supplier {s}, which the supplier register does not hold')
    if s != 'open-source':
        c = contracts.get(p.get('contract'), {})
        holders = c.get('supplier') if isinstance(c.get('supplier'), list) else [c.get('supplier')]
        if s not in holders:
            errors.append(f'{k}: names contract {p.get("contract")}, which {s} does not hold')

# (2) The inventory.
fielded = {k for k, r in inv.items() if r.get('origin') == 'third-party' and r.get('lifecycle') == 'fielded'}
for k in sorted(fielded - set(reg.get('products') or {})):
    errors.append(f'fielded product {k} has no entry in the register')
for k in sorted(set(reg.get('products') or {}) - fielded):
    errors.append(f'{k}: is not a fielded third-party application record, so it belongs under pending_records')
for k, p in (reg.get('pending_records') or {}).items():
    if k in inv:
        errors.append(f'{k}: now has an application record, so it moves to products')
    if p.get('status') == 'sbom' and not p.get('version'):
        errors.append(f'{k}: records the version it fields')

# (3) Status.
for k, p in products.items():
    st = p.get('status')
    version = str(inv[k]['version']) if k in inv else str(p.get('version'))
    if st == 'sbom':
        rec = by_id.get(p.get('intake'))
        if not rec or rec.get('product') != k or rec.get('result') != 'accepted' or str(rec.get('version')) != version:
            errors.append(f'{k}: needs an accepted intake record for the fielded version {version}')
    elif st == 'gap':
        found = [f for f in suppliers.get(p.get('supplier'), {}).get('findings') or [] if f.get('id') == p.get('finding')]
        if not found:
            errors.append(f'{k}: a gap names a finding against {p.get("supplier")} in the supplier register')
        if len(str(p.get('monitoring', ''))) < 40:
            errors.append(f'{k}: a gap says how the product\'s monitoring is tightened')
    elif st == 'requested':
        due = as_date(p.get('due'))
        if not due:
            errors.append(f'{k}: a request names the date it is due')
        elif due < clock:
            errors.append(f'{k}: the SBOM was due {due} and has not arrived, so it is a supplier register finding now')
    elif st == 'fleet':
        if p.get('supplier') != 'aircraft-manufacturer':
            errors.append(f'{k}: only fleet equipment follows DI-3.5')
    else:
        errors.append(f'{k}: status {st} is not sbom, gap, requested, or fleet')

# (4) Intake records.
formats = {f'CycloneDX {v}' for v in reg['criteria']['formats']['CycloneDX']} | set(reg['criteria']['formats']['SPDX'])
ids = [i.get('id') for i in intakes]
for i in intakes:
    who = i.get('id') or '(no id)'
    if not re.fullmatch(r'SBI-\d{4}', str(who)) or ids.count(who) != 1:
        errors.append(f'{who}: needs a unique ID of the form SBI-NNNN')
    if i.get('product') not in products:
        errors.append(f'{who}: names product {i.get("product")}, which the register does not hold')
    if i.get('format') not in formats:
        errors.append(f'{who}: {i.get("format")} is not a format the criteria accept')
    got = i.get('received')
    if got != PENDING and (not as_date(got) or as_date(got) > clock):
        errors.append(f'{who}: is received on a date no later than the clock')
    if i.get('result') == 'rejected' and not i.get('reasons'):
        errors.append(f'{who}: a rejection gives its reasons')
    elif i.get('result') == 'accepted' and not (isinstance(i.get('components'), int) and i['components'] > 0):
        errors.append(f'{who}: an accepted SBOM records its component count')
    elif i.get('result') not in ('accepted', 'rejected'):
        errors.append(f'{who}: is accepted or rejected')

# (5) VEX records and supplier actions.
has_sbom = {k for k, p in products.items() if p.get('status') == 'sbom'}
for v in reg.get('vex') or []:
    if not re.fullmatch(r'VXI-\d{4}', str(v.get('id'))) or v.get('product') not in has_sbom:
        errors.append(f'{v.get("id")}: a VEX record has a VXI-NNNN ID and a product with an accepted SBOM')
    if not isinstance(v.get('accepted'), int) or not isinstance(v.get('refused'), int):
        errors.append(f'{v.get("id")}: records how many statements were accepted and refused')
for a in reg.get('supplier_actions') or []:
    if not re.fullmatch(r'SA-\d{4}', str(a.get('id'))) or a.get('product') not in has_sbom:
        errors.append(f'{a.get("id")}: a supplier action has an SA-NNNN ID and a product with an accepted SBOM')
    if not re.fullmatch(r'VULN-\d+', str(a.get('ticket'))) or a.get('tier') not in ('3-day-triage', '3-day', '14-day'):
        errors.append(f'{a.get("id")}: a supplier action names its VULN ticket and a material tier')

# (6) Dependency-Track and the template.
dt_settings = load('infra', 'kubernetes', 'dependency-track', 'settings.yaml')
vi = dt_settings.get('vendor_intake') or {}
sa, bind = vi.get('service_account') or {}, vi.get('binding') or {}
if not sa.get('name') or set(sa.get('permissions') or []) - {'BOM_UPLOAD', 'PROJECT_CREATION_UPLOAD', 'VIEW_PORTFOLIO', 'VIEW_VULNERABILITY', 'VULNERABILITY_ANALYSIS'}:
    errors.append('the vendor-intake account may only upload, read findings, and record analyses')
if 'program-office/supplier-deliveries' not in str(bind.get('subject')) or 'claims.ref_protected == "true"' not in str(bind.get('condition')):
    errors.append('only the supplier deliveries project\'s protected branch may sign in as the vendor-intake account')
tpl = read('infra', 'pipeline', 'templates', 'vendor-sbom.gitlab-ci.yml')
for need, why in ((f'service_account={sa.get("name")}', 'sign in as the vendor-intake account'),
                  ('tools/suppliers/sbom_intake.py', 'validate each SBOM'), ('tools/suppliers/vex_intake.py', 'decide each VEX statement'),
                  (f'projectTags=$TAGS,fielded,{vi.get("project_tag")}', 'tag each project with its VPMP tags, fielded, and vendor')):
    if need not in tpl:
        errors.append(f'the intake template must {why}')
rules = [r for r in (dt_settings.get('notifications') or {}).get('rules', []) if r.get('group') == 'NEW_VULNERABILITY' and 'fielded' in r.get('tags', [])]
if not rules:
    errors.append('no ticket rule reads fielded projects, so vendor findings would open no tickets')

# (7) The plans.
asp = read('tools', 'github', 'wiki', 'Application-Security-Plan.md').split('## 3. ', 1)[-1].split('\n## 4. ', 1)[0]
scrm = read('tools', 'github', 'wiki', 'Supply-Chain-Risk-Management-Plan.md').split('## 3. ', 1)[-1].split('\n## 4. ', 1)[0]
for name, text in (('ASP Section 3', asp), ('SCRM Plan Section 3', scrm)):
    if 'tools/suppliers/sboms.yaml' not in text:
        errors.append(f'{name} must name tools/suppliers/sboms.yaml')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
st = {}
for p in products.values():
    st[p['status']] = st.get(p['status'], 0) + 1
print(f'Vendor SBOM intake: {len(products)} products ({", ".join(f"{n} {k}" for k, n in sorted(st.items()))}), '
      f'{len(intakes)} intake records, {len(reg.get("vex") or [])} VEX records, {len(reg.get("supplier_actions") or [])} supplier actions')
