"""Reconcile each site's badges with the roster the directory gives. ID-1.10.4, under AMP
Section 4 and infra/identity/pacs.yaml.

Each quarter every operator exports the badges holding a KESTREL area, one row per badge
with its DoD ID number, its KESTREL areas, and its card status. The job passes those
exports with the directory's anchored accounts, as pacs_roster.py reads them. A finding
is one of three kinds:
  no-identity     the badge carries a DoD ID number no KESTREL account holds
  not-authorized  an account holds the number, but the roster has no row at that site,
                  because the person's accounts are disabled or grant no area there
  extra-area      the badge holds an area the person's roster row at that site does not
A roster area missing from a badge is listed under pending, since a badge office cannot
match a card the person has not yet brought in. A revoked or expired card holds nothing,
so it is skipped.

Usage: python pacs_reconcile.py input.json   (prints the findings as JSON)
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pacs_roster import REG, by_site, roster  # noqa: E402

INACTIVE = {'revoked', 'expired', 'suspended'}


def reconcile(accounts, exports):
    expected = {site: {r['dod_id']: set(r['areas'].split()) for r in rows}
                for site, rows in by_site(roster(accounts)).items()}
    known = {str(a['dod_id']) for a in accounts if a.get('dod_id')}
    kestrel_areas = {a['id']: a['site'] for a in REG['areas']}
    findings, pending = [], []
    for site, badges in sorted(exports.items()):
        want = expected.get(site, {})
        seen = set()
        for b in badges:
            dod_id = str(b['dod_id'])
            if b.get('card_status') in INACTIVE:
                continue
            held = {a for a in b.get('areas', []) if kestrel_areas.get(a) == site}
            if not held:
                continue
            seen.add(dod_id)
            if dod_id not in known:
                findings.append({'site': site, 'dod_id': dod_id, 'kind': 'no-identity', 'areas': sorted(held)})
            elif dod_id not in want:
                findings.append({'site': site, 'dod_id': dod_id, 'kind': 'not-authorized', 'areas': sorted(held)})
            elif held - want[dod_id]:
                findings.append({'site': site, 'dod_id': dod_id, 'kind': 'extra-area', 'areas': sorted(held - want[dod_id])})
            if dod_id in want and want[dod_id] - held:
                pending.append({'site': site, 'dod_id': dod_id, 'areas': sorted(want[dod_id] - held)})
        for dod_id in sorted(set(want) - seen):
            pending.append({'site': site, 'dod_id': dod_id, 'areas': sorted(want[dod_id])})
    return {'findings': findings, 'pending': pending}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    print(json.dumps(reconcile(data['accounts'], data['exports']), indent=2))
