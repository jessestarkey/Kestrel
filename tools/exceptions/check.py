"""Check every policy exception KESTREL holds. GV-2.2.1 and GV-2.2.2.

The rules, from the GV-2.2 design and Governance Program Charter Section 5:
  (1) Index. Every tool register named in register.yaml exists and holds its list. Every
      exception-shaped key in infra/ and tools/ is either an indexed register or listed
      as not an exception, with its reason.
  (2) Content. Every active exception names an owner, an approver, and an end date. It
      names its reason and compensating measures, or its approver cites the board
      decision or risk acceptance that holds them.
  (3) Term. No exception runs longer than one year from its approval, or its register's
      own tighter limit. An exception whose end comes from a risk acceptance needs that
      acceptance to exist.
  (4) Expiry. No active exception is past its end on the clock, since at expiry it is
      remediated, re-justified, or escalated. One that ends within the notice period is
      reported, and one already renewed the set number of times is reported for the
      steering committee.
  (5) Exceptions no tool register holds. Each departs from a named document in the policy
      framework, cites a granted risk acceptance of kind Policy exception, and ends no
      later than that acceptance. One that has ended records its outcome, and an expired
      one names the open finding or POA&M item it became.
  (6) The charter's Section 5 states the term, the notice, the refusal of a request with no
      end date, the steering committee's part in renewals, and links the register page.

Run from the repository root: python tools/exceptions/check.py [register.yaml [acceptances.yaml]]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exceptions as X  # noqa: E402

ROOT = X.ROOT
reg = X.load(sys.argv[1] if len(sys.argv) > 1 else None)
acc_path = sys.argv[2] if len(sys.argv) > 2 else None
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
fw = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'policy', 'framework.yaml'), encoding='utf-8'))
charter = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Governance-Program-Charter.md'), encoding='utf-8').read()
# Keys a register of exceptions is likely to use, and the suffix STIG tailoring uses.
SHAPED = {'exceptions', 'waivers', 'exemptions', 'overrides', 'deviations', 'extension', 'extensions', 'accepted',
          'admission', 'disabled_rules', 'file_suppressions', 'dismissed', 'security_exceptions'}
STATUSES = {'granted', 'remediated', 're-justified', 'escalated', 'expired'}
CITES = re.compile(r'^(CCB|ACC)-\d{4}-\d{3}$')
errors, notices = [], []
MAX, NOTICE, RENEW = reg['max_days'], reg['notice_days'], reg['renewals_before_committee']

# (1) Index.
for r in reg.get('registers') or []:
    path = os.path.join(ROOT, r['file'])
    if not os.path.exists(path):
        errors.append(f"{r['id']}: {r['file']} does not exist")
        continue
    doc = yaml.safe_load(open(path, encoding='utf-8'))
    if not X.present(doc, r['path']):
        errors.append(f"{r['id']}: {r['file']} holds no {r['path']}")
    for k in ('id', 'approver', 'ends'):
        if k not in r['fields'] and not (k == 'ends' and r.get('ends_from')):
            errors.append(f"{r['id']}: must map the {k} field")
indexed = [{'file': r['file'], 'path': r['path']} for r in reg.get('registers') or []]
listed = indexed + (reg.get('not_exceptions') or [])
for x in reg.get('not_exceptions') or []:
    if not x.get('why'):
        errors.append(f"{x['file']} {x['path']}: needs the reason it is not an exception")


def walk(o, path, f, hits):
    if isinstance(o, dict):
        for k, v in o.items():
            p = f'{path}.{k}' if path else str(k)
            if isinstance(k, str) and (k in SHAPED or k.endswith('_deviations')) and isinstance(v, (list, dict)):
                hits.append((f, p))
            walk(v, p, f, hits)
    elif isinstance(o, list):
        for v in o:
            walk(v, f'{path}[]', f, hits)


hits = []
for base in ('infra', 'tools'):
    for dp, dn, fn in os.walk(os.path.join(ROOT, base)):
        dn[:] = [d for d in dn if d not in ('tests', '.terraform', 'node_modules')]
        for n in fn:
            if n.endswith(('.yaml', '.yml')):
                f = os.path.relpath(os.path.join(dp, n), ROOT).replace('\\', '/')
                if f == 'tools/exceptions/register.yaml':
                    continue
                try:
                    for d in yaml.safe_load_all(open(os.path.join(dp, n), encoding='utf-8')):
                        walk(d, '', f, hits)
                except yaml.YAMLError:
                    continue
for f, p in sorted(set(hits)):
    norm = re.sub(r'^modes\.[^.]+\.', 'modes.*.', p)
    if not X.matches(listed, f, norm):
        errors.append(f'{f}: {p} looks like an exception register but is not in the index')

def year_after(d):
    try:
        return d.replace(year=d.year + MAX // 365)
    except ValueError:
        return d.replace(year=d.year + MAX // 365, day=28)


# (2) to (4), for every exception.
items = X.entries(reg, acc_path)
for e in items:
    if not e['active']:
        continue
    name = f"{e['register']} {e['id']}"
    for k in ('id', 'owner', 'approver', 'ends'):
        if not e.get(k):
            errors.append(f'{name}: needs its {k}')
    for k in ('reason', 'compensating'):
        if k in e['unmapped']:
            if not CITES.match(str(e.get('approver', ''))):
                errors.append(f'{name}: keeps no {k}, so its approver must cite the decision or acceptance that does')
        elif not e.get(k):
            errors.append(f'{name}: needs its {k}')
    ends, approved = X.day(e.get('ends')), X.day(e.get('approved'))
    if e.get('ends') and not ends:
        errors.append(f'{name}: its end date does not read as a date')
    if not ends:
        continue
    if approved:
        # The common limit is a calendar year, so a term across 29 February still fits.
        latest = approved + dt.timedelta(days=e['max_days']) if e['max_days'] else year_after(approved)
        if ends > latest:
            errors.append(f'{name}: ends {ends}, past the latest end its approval allows, {latest}')
    if ends < clock:
        errors.append(f'{name}: ended {ends}, and must be remediated, re-justified, or escalated rather than left to lapse')
    elif (ends - clock).days <= NOTICE:
        step = ('its next renewal goes to the steering committee' if e['renewals'] >= RENEW
                else 'remediate, re-justify, or escalate')
        notices.append(f"{name}: ends {ends}, owner {e['owner']}, approver {e['approver']}, {step}")
    if e['renewals'] > RENEW and not (e.get('entry') or {}).get('committee'):
        errors.append(f'{name}: renewed {e["renewals"]} times without the steering committee')

# (5) Exceptions no tool register holds.
ids = [e.get('id') for e in reg.get('exceptions') or []]
if len(ids) != len(set(ids)):
    errors.append('policy exceptions: an ID is used twice')
for x in items:
    if x['register'] != 'policy':
        continue
    e, acc, name = x['entry'], x['acceptance'], f"policy {x['id']}"
    if not re.fullmatch(r'PEX-\d{4}-\d{3}', str(e.get('id'))):
        errors.append(f'{name}: needs an ID of the form PEX-YYYY-NNN')
    doc = str(e.get('requirement', {}).get('document', ''))
    if doc not in fw['documents'] or not e.get('requirement', {}).get('section'):
        errors.append(f'{name}: must name the framework document and section it departs from')
    if e.get('status') not in STATUSES:
        errors.append(f"{name}: status {e.get('status')} is not one of {sorted(STATUSES)}")
    if not acc or acc.get('source', {}).get('kind') != reg['request']['acceptance_kind']:
        errors.append(f'{name}: must cite a risk acceptance of kind {reg["request"]["acceptance_kind"]}')
    else:
        if e.get('status') == 'granted' and acc.get('status') != 'granted':
            errors.append(f'{name}: is granted, but its acceptance is {acc.get("status")}')
        if X.day(e.get('ends')) and X.day(e.get('ends')) > X.A.expires_on(acc):
            errors.append(f'{name}: ends after its acceptance does')
        if X.day(e.get('approved')) != X.day(acc.get('decided')):
            errors.append(f'{name}: its approval date must be its acceptance\'s decision date')
    if e.get('status') != 'granted' and not e.get('outcome'):
        errors.append(f'{name}: has ended, so it must record its outcome')
    if e.get('status') == 'expired' and not re.search(r'POAM-\d{4}-\d{3}|finding', str(e.get('outcome', ''))):
        errors.append(f'{name}: an expired exception names the open finding or POA&M item it became')

# (6) The charter's Section 5.
sec5 = ' '.join(charter.split('## 5. ', 1)[-1].split('\n## ', 1)[0].split())
for ph in ('longer than one year', f'{NOTICE} days before', 'without an end date is refused', 'steering committee',
           '](Policy-Exception-Register)'):
    if ph not in sec5:
        errors.append(f"the charter's Section 5 does not state \"{ph}\"")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
for n in notices:
    print(f'notice: {n}')
active = [e for e in items if e['active']]
print(f"{len(active)} active exceptions across {len(reg['registers'])} tool registers and the policy register, "
      f"none past its end, {len(notices)} ending within {NOTICE} days")
