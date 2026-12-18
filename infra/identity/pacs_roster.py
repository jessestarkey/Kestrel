"""Build the physical access roster the badge offices import. ID-1.10.1, under AMP
Section 4 and infra/identity/pacs.yaml.

The daily job passes the directory's accounts that carry a DoD ID number, each with its
display name, team, enabled state, distinguished name, entitlement bundles, and privileged
tiers. A person gets a row when (1) an account carrying their DoD ID number is enabled
and outside the Disabled OU, and (2) a bundle or tier they hold grants at least one area.
Their row joins the areas every such account grants, so a Tier 0 administrator's separate
Tier 0 account adds the Tier 0 cage to the same person's badge. Each site gets its own
roster, holding only its own areas.

Usage: python pacs_roster.py accounts.json OUTDIR
It writes one CSV per site and prints each file's SHA-384 hash, which the job records
on the service desk request beside the attachment.
"""
import csv, hashlib, io, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'pacs.yaml'), encoding='utf-8'))


def grants(account):
    """The areas one account's bundles and tiers grant."""
    b, t = set(account.get('bundles', [])), set(account.get('privileged_tiers', []))
    return {a['id'] for a in REG['areas'] if b & set(a.get('bundles', [])) or t & set(a.get('tiers', []))}


def roster(accounts):
    """One row per person, keyed by DoD ID number, with every area their live accounts grant."""
    people = {}
    for a in accounts:
        if not a.get('enabled') or 'OU=Disabled,' in a.get('dn', '') or not a.get('dod_id'):
            continue
        p = people.setdefault(str(a['dod_id']), {'dod_id': str(a['dod_id']), 'display_name': '', 'team': '', 'areas': set()})
        p['areas'] |= grants(a)
        # The person's own account names them, not a tier account.
        if not a.get('privileged_tiers'):
            p['display_name'], p['team'] = a.get('display_name', ''), a.get('team', '')
    return [p for _, p in sorted(people.items()) if p['areas']]


def by_site(rows):
    """Each site's roster, with only that site's areas."""
    site_of = {a['id']: a['site'] for a in REG['areas']}
    out = {s['site']: [] for s in REG['systems']}
    for r in rows:
        for site in out:
            mine = sorted(a for a in r['areas'] if site_of[a] == site)
            if mine:
                out[site].append({**r, 'areas': ' '.join(mine)})
    return out


def to_csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=REG['roster']['fields'], lineterminator='\n', extrasaction='ignore')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    os.makedirs(sys.argv[2], exist_ok=True)
    for site, rows in by_site(roster(json.load(open(sys.argv[1], encoding='utf-8')))).items():
        text = to_csv(rows)
        path = os.path.join(sys.argv[2], f'roster-{site}.csv')
        open(path, 'w', encoding='utf-8', newline='').write(text)
        print(f"{path} {hashlib.sha384(text.encode('utf-8')).hexdigest()} {len(rows)} people")
