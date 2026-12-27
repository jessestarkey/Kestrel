"""Check the clause library and the contract security record. GV-3.2.1 to GV-3.2.4.

The rules:
  (1) Library. Every clause names a known set and says whether it flows down. A regulatory
      clause has a title and a date. The NIST SP 800-171 revision is stated with its basis.
  (2) Coverage. Every contract in the Security Implementation Plan's contracting table, and
      the prime contract, has a record, and no record names a contract the table lacks.
      Each named supplier is in the supplier register, and an executed date matches the
      register's award.
  (3) Clause sets. A contract carries every set its kinds require, and the base set unless
      it is a DoD service agreement. Every clause the contracting table names for it
      resolves to a library clause in a set it carries or among its specific clauses, and
      every headline clause of a set it carries is named in the table.
  (4) Flow-down verification. An executed contract was verified on or after its award. A
      clause the table marks as new was added to an executed contract by a modification
      the supplier accepted before the verification. Every subcontract holding CUI had its
      flow-down verified on or after the contract's verification, and is a CUI holder.
      A contract not yet executed is verified before award, or names what it awaits.
  (5) Compliance monitoring. Every executed contract has a yearly review on or after its
      award, a next review within a year that has not passed, and a result. A finding
      names a finding in the supplier register for that contract's supplier.
  (6) CUI on external systems. Every contract with CUI kind has at least one CUI holder.
      Each holder was assessed against the revision the library names, within three years,
      holds a current CMMC Level 2 certificate affirmed within the year, and was verified
      before any CUI was shared. A holder that recertified held its first certificate,
      first_certified, before the first share.
      A holder whose certificate lapsed passes only while the government AO's ruling on the
      gap stands: new CUI stopped and the copies made read-only within a day of the lapse,
      and the clock not past the ruling's return_or_destroy_by date.

Run from the repository root: python tools/contracts/check.py [contracts.yaml] [clauses.yaml]
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sip'))
from catalog import CONTRACTS  # noqa: E402

rec = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'contracts.yaml'), encoding='utf-8'))
lib = yaml.safe_load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'clauses.yaml'), encoding='utf-8'))
sup = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml'), encoding='utf-8'))['suppliers']
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
errors = []
KINDS = {'software', 'hardware', 'cloud', 'service', 'cui', 'development', 'identity', 'personnel', 'service-agreement'}


def day(v):
    if v in rec.get('deliveries', {}):
        v = rec['deliveries'][v]
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def years_after(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:
        return d.replace(year=d.year + n, day=28)


# (1) Library.
sets, clauses = lib['sets'], lib['clauses']
phrase = {}
for cid, c in clauses.items():
    if c.get('set') not in sets:
        errors.append(f'{cid}: unknown set {c.get("set")}')
    if not c.get('title') or 'flowdown' not in c:
        errors.append(f'{cid}: needs a title and a flowdown value')
    if not cid.startswith('KC-') and not c.get('date'):
        errors.append(f'{cid}: a regulatory clause needs its published date')
    for p in ([c['catalog']] if isinstance(c.get('catalog'), str) else c.get('catalog') or []):
        phrase[p.lower()] = cid
nist = lib.get('nist_800_171') or {}
if nist.get('revision') not in (2, 3) or not nist.get('basis'):
    errors.append('the library must state the NIST SP 800-171 revision and its basis')
for d in rec.get('deliveries', {}).values():
    if day(d) > clock:
        errors.append(f'a delivery is dated {d}, after the clock')

# (2) Coverage.
contracts = rec['contracts']
for c in sorted(set(CONTRACTS) - set(contracts)):
    errors.append(f'{c}: the contracting table has this contract, but no record does')
for c in sorted(set(contracts) - set(CONTRACTS) - {'prime'}):
    errors.append(f'{c}: is not a contract in the Security Implementation Plan')
holders = {}
for h in rec.get('cui_holders', []):
    holders.setdefault(h['contract'], []).append(h)

for cid, c in contracts.items():
    kinds = set(c.get('kinds') or [])
    if not kinds or kinds - KINDS:
        errors.append(f'{cid}: kinds must be from {", ".join(sorted(KINDS))}')
    names = c.get('supplier') or []
    names = [names] if isinstance(names, str) else names
    for s in names:
        if s not in sup:
            errors.append(f'{cid}: names supplier {s}, which is not in the supplier register')
        elif c.get('executed') and str(sup[s].get('awarded')) != str(c['executed']):
            errors.append(f'{cid}: executed {c["executed"]}, but the register shows {s} awarded {sup[s].get("awarded")}')
    if not names and not c.get('party'):
        errors.append(f'{cid}: needs a supplier or a party')

    # (3) Clause sets.
    carries = set(c.get('carries') or [])
    need = {k for k in kinds if k in sets} | ({'base'} if 'service-agreement' not in kinds else set())
    for s in sorted(need - carries):
        errors.append(f'{cid}: its kinds require the {s} set, which it does not carry')
    specific = set(c.get('specific') or [])
    for k in specific:
        if clauses.get(k, {}).get('set') != 'specific':
            errors.append(f'{cid}: {k} is not a specific clause in the library')
    table = CONTRACTS[cid][1] if cid in CONTRACTS else ''
    named = [p.strip() for p in table.split(', ') if p.strip()] if table else []
    for p in named:
        k = phrase.get(p.lower())
        if not k:
            errors.append(f'{cid}: the contracting table names "{p}", which is not in the library')
        elif clauses[k]['set'] not in carries and k not in specific:
            errors.append(f'{cid}: the table names {k}, from the {clauses[k]["set"]} set, which the contract does not carry')
    if cid in CONTRACTS:
        for k, cl in clauses.items():
            if cl.get('headline') and cl['set'] in carries:
                ps = [cl['catalog']] if isinstance(cl['catalog'], str) else cl['catalog']
                if not any(p in named for p in ps):
                    errors.append(f'{cid}: carries the {cl["set"]} set, but the contracting table does not name {k}')

    # (4) Flow-down verification.
    new = re.search(r'New clause needed \(([^)]*)\)', CONTRACTS[cid][2]) if cid in CONTRACTS else None
    new_ids = {phrase.get(p.strip().lower()) for p in new.group(1).split(',')} if new else set()
    if None in new_ids:
        errors.append(f'{cid}: the table marks a new clause the library does not hold')
    if c.get('executed'):
        award = day(c['executed'])
        if award > clock:
            errors.append(f'{cid}: executed after the clock')
        if not c.get('verified') or day(c['verified']) < award:
            errors.append(f'{cid}: an executed contract needs a verification on or after its award')
        elif day(c['verified']) > clock:
            errors.append(f'{cid}: verified after the clock')
        mod = c.get('modification')
        if new_ids:
            if not mod or not new_ids <= set(mod.get('adds', [])):
                errors.append(f'{cid}: a clause the table marks as new needs a modification that adds it')
        if mod:
            if not mod.get('id') or not mod.get('accepted'):
                errors.append(f'{cid}: a modification needs an ID and an acceptance')
            elif c.get('verified') and day(mod['accepted']) > day(c['verified']):
                errors.append(f'{cid}: verified before its modification was accepted')
            for k in mod.get('adds', []):
                if k not in clauses:
                    errors.append(f'{cid}: its modification adds {k}, which is not in the library')
        for sc in c.get('subcontracts') or []:
            if not sc.get('flowed') or (c.get('verified') and day(sc['flowed']) < day(c['verified'])):
                errors.append(f'{cid}: the flow-down to {sc.get("party")} needs a verification on or after the contract\'s')
            if sc.get('holds_cui') and sc['party'] not in [h['party'] for h in holders.get(cid, [])]:
                errors.append(f'{cid}: {sc["party"]} holds CUI but is not a CUI holder')
    elif not c.get('awaiting'):
        names_awarded = [s for s in names if sup.get(s, {}).get('awarded')]
        if names_awarded:
            errors.append(f'{cid}: the register shows an award, but the contract has no executed date')

    # (5) Compliance monitoring.
    if c.get('executed'):
        r = c.get('review')
        if not r:
            errors.append(f'{cid}: an executed contract needs a yearly compliance review')
            continue
        on, nxt = day(r['held']), day(r['next'])
        if on < day(c['executed']) or on > clock:
            errors.append(f'{cid}: its review must fall between its award and the clock')
        if nxt > years_after(on, 1) or nxt < clock:
            errors.append(f'{cid}: its next review must be within a year of the last and not past')
        if r.get('result') not in ('met', 'finding'):
            errors.append(f'{cid}: a review result is met or finding')
        if r.get('result') == 'finding':
            ids = {f['id'] for s in names for f in sup.get(s, {}).get('findings', [])}
            if not r.get('findings') or set(r['findings']) - ids:
                errors.append(f'{cid}: a finding must name the supplier register\'s finding for its supplier')

    # (6) CUI holders by contract.
    if 'cui' in kinds and not holders.get(cid):
        errors.append(f'{cid}: holds CUI, but no CUI holder is recorded for it')

for h in rec.get('cui_holders', []):
    who = h.get('party')
    if h.get('contract') not in contracts or 'cui' not in contracts[h['contract']].get('kinds', []):
        errors.append(f'{who}: its contract does not carry the CUI set')
    if h.get('assessed_against') != nist.get('revision'):
        errors.append(f'{who}: assessed against Revision {h.get("assessed_against")}, but the library requires Revision {nist.get("revision")}')
    if not h.get('sprs_assessment') or years_after(day(h['sprs_assessment']), 3) < clock:
        errors.append(f'{who}: needs an SPRS assessment within three years')
    cm = h.get('cmmc') or {}
    gap, ruling = h.get('status_gap') or {}, h.get('ao_ruling') or {}
    lapse_ok = bool(cm.get('expires') and gap.get('start') and gap.get('read_only') and h.get('cui_stopped')
                    and ruling.get('return_or_destroy_by'))
    if lapse_ok:
        grace = day(cm['expires']) + dt.timedelta(days=1)
        lapse_ok = (day(h['cui_stopped']) <= grace and day(gap['read_only']) <= grace
                    and clock <= day(ruling['return_or_destroy_by']))
    if cm.get('level', 0) < 2 or not cm.get('expires') or day(cm['expires']) < clock:
        if not lapse_ok:
            errors.append(f'{who}: needs a current CMMC Level 2 certificate')
    elif years_after(day(cm['certified']), 3) < day(cm['expires']):
        errors.append(f'{who}: a CMMC certificate runs three years at most')
    if not cm.get('affirmed') or years_after(day(cm['affirmed']), 1) < clock:
        errors.append(f'{who}: needs a CMMC affirmation within the year')
    if not h.get('verified') or not h.get('shared') or day(h['verified']) > day(h['shared']):
        errors.append(f'{who}: must be verified before any CUI is shared')
    elif (cm.get('first_certified') or cm.get('certified')) and day(cm.get('first_certified') or cm['certified']) > day(h['shared']):
        errors.append(f'{who}: CUI was shared before its CMMC certificate')
    for k in ('verified', 'shared'):
        if h.get(k) and day(h[k]) > clock:
            errors.append(f'{who}: {k} after the clock')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
done = sum(1 for c in contracts.values() if c.get('executed'))
print(f'{len(clauses)} clauses in {len(sets)} sets, {len(contracts)} contracts ({done} executed, each verified and reviewed), '
      f'{len(rec["cui_holders"])} CUI holders verified against NIST SP 800-171 Revision {nist["revision"]}')
