"""Check KESTREL's publicly accessible content. DA-1.7.3.

The rules, from the DA-1.7 design and AC-22:
  (1) Every poster was designated by the program manager and briefed before posting.
  (2) Every item names a designated poster and passed both the OPSEC and the foreign
      disclosure review, cleared and dated no later than its posting.
  (3) Each item's text holds nothing nonpublic: no CUI marking, private address,
      internal host name, cloud identifier, CCSD reference, aircraft or payload detail,
      or the name of anyone in the appointment register or on the review board.
  (4) A posted item is rechecked at least every recheck_months, and the next recheck is
      not past the demo clock. A finding on a recheck records the content removed.

A date may read DATE-PENDING until the board records it.
Run from the repository root: python tools/privacy/check_public.py [public-content.yaml]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'public-content.yaml'), encoding='utf-8'))
load = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
people = {l['holder'] for l in load('tools', 'appointments', 'register.yaml')['letters']}
people |= {m['holder'] for m in load('tools', 'ai', 'board.yaml')['members']}
people |= {p['name'] for p in reg.get('posters') or []}
errors = []


def day(v):
    """A date, None for DATE-PENDING, or False when the value is neither."""
    if v == 'DATE-PENDING':
        return None
    try:
        return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))
    except ValueError:
        return False


def months(d, n):
    m = d.month - 1 + n
    return datetime.date(d.year + m // 12, m % 12 + 1, min(d.day, 28))


def scan(text):
    hits = [p['name'] for p in reg['nonpublic'] if re.search(p['regex'], text, re.I)]
    return hits + [f'the name {n}' for n in sorted(people) if n in text]


# (1)
posters = {}
for p in reg.get('posters') or []:
    if 'program manager' not in str(p.get('designated_by', '')) or day(p.get('designated')) is False or day(p.get('briefed')) is False or not p.get('briefing'):
        errors.append(f"{p.get('name')}: a poster is designated by the program manager and briefed")
    posters[p.get('name')] = p
for it in reg.get('items') or []:
    iid = it.get('id', '?')
    posted = day(it.get('posted')) if it.get('posted') else None
    # (2)
    p = posters.get(it.get('poster'))
    if not p:
        errors.append(f'{iid}: the poster is not designated')
    elif posted and (not day(p.get('briefed')) or day(p['briefed']) > posted):
        errors.append(f'{iid}: the poster was not briefed before posting')
    for kind, who in reg['reviews_required'].items():
        r = next((r for r in it.get('reviews') or [] if r.get('kind') == kind), None)
        d = day(r.get('date')) if r else False
        if not r or r.get('result') != 'cleared' or r.get('by') not in who or d is False or (posted and (d is None or d > posted)):
            errors.append(f'{iid}: the {kind} review cleared it, by {who}, before posting')
    # (3)
    path = os.path.join(ROOT, str(it.get('content', '')))
    if not os.path.isfile(path):
        errors.append(f'{iid}: its content is not in the repository')
    else:
        for h in scan(open(path, encoding='utf-8').read()):
            errors.append(f'{iid}: the content holds nonpublic information: {h}')
    # (4)
    if posted:
        last = max([posted] + [day(r['date']) for r in it.get('rechecks') or [] if day(r.get('date'))])
        if months(last, reg['recheck_months']) < clock:
            errors.append(f'{iid}: its yearly recheck is past due')
        for r in it.get('rechecks') or []:
            if r.get('result') == 'found' and not it.get('removed'):
                errors.append(f'{iid}: a recheck that found nonpublic content records what was removed')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
items = reg.get('items') or []
print(f"Public content: {len(posters)} designated poster, {len(items)} items, {sum(bool(i.get('posted')) for i in items)} posted, "
      'each reviewed for OPSEC and foreign disclosure, scanned clean, and rechecked on time')
