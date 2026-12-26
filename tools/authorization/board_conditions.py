"""Keep the open board conditions list the AO asked for under C6 of IATT-2028-EXT. GV-5.7.3.

The list pairs every open condition in the Configuration Control Board decision log with
the component it names, what kind of condition it is, and whether the component carries
test traffic, as the records show it. It lives in board-conditions.yaml, keyed by a short
digest of the condition's text, so a reworded condition is looked at again. This file
writes the Open Board Conditions wiki page from it.

The rules --check holds:
  (1) Every open condition in the decision log has exactly one entry, and every entry
      matches an open condition, with the same deciding entry.
  (2) Each entry names its component, a kind (confirm, build, or decide), and a test
      traffic standing the register defines. A decide condition names a decision, record,
      or person, so its standing is "no component", and only a decide condition has it.
  (3) A standing of "carries" or "none" cites the record that shows it. A component that
      carries test traffic under an open confirm or build condition fails, unless the
      entry records that the traffic stopped and the AO was told on the day it was found.
  (4) Each delivery of the list is dated on or before the clock and names its record.
  (5) The wiki page is the one this file writes.
  (6) From the live confirmation date the register sets (R-3 of RAR-2029-01), every
      confirm or build condition on a component that will carry production traffic
      names its tier, flight safety and keys or mission data, and an open POA&M item for
      that tier that cites SAR-2030-005. A component that will never carry production
      traffic says why. The page lists the conditions in tier order, so the ranking by
      mission criticality is the order the owning teams confirm them in.

Run from the repository root:
    python tools/authorization/board_conditions.py            # write the wiki page
    python tools/authorization/board_conditions.py --check [register] [log] [--no-page]
    python tools/authorization/board_conditions.py --sync     # add new conditions, drop closed ones
A synced entry for a new condition has no component, so --check fails until the ISSM and
the chief engineer fill it in.
"""
import datetime as dt, hashlib, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
REGISTER = os.path.join(HERE, 'board-conditions.yaml')
LOG = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md')
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Open-Board-Conditions.md')
KINDS = ('confirm', 'build', 'decide')
TIERS = {'flight-safety-and-keys': 'Flight safety and keys', 'mission-data': 'Mission data'}
POAM = os.path.join(ROOT, 'tools', 'poam', 'poam.yaml')
START, END = '<!-- conditions:start -->', '<!-- conditions:end -->'


def day(v):
    return v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def key(text):
    return hashlib.sha256(' '.join(text.split()).encode('utf-8')).hexdigest()[:8]


def open_conditions(log_text):
    """Each row of the log's Open conditions table, in its order."""
    part = re.search(r'^## Open conditions\n(.*?)(?=^## |\Z)', log_text.replace('\r\n', '\n'), re.M | re.S)
    rows = []
    for line in (part.group(1) if part else '').splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 4 and re.match(r'CCB-(\d{4}-\d{3}|PENDING)', cells[0]):
            rows.append({'from': cells[0], 'condition': cells[1], 'owner': cells[2], 'due': cells[3], 'key': key(cells[1])})
    return rows


def check(reg, rows, clock, poam=None):
    errors = []
    poam = poam if poam is not None else {i['id']: i for i in yaml.safe_load(open(POAM, encoding='utf-8')).get('items') or []}
    r3 = reg.get('live_confirmation') or {}
    standings = reg.get('standings') or {}
    entries = reg.get('conditions') or []
    by_key = {}
    for e in entries:
        if e.get('key') in by_key:
            errors.append(f"(1) {e.get('key')} has more than one entry")
        by_key[e.get('key')] = e
    seen = set()
    for r in rows:
        if r['key'] in seen:
            errors.append(f"(1) two open conditions share the text of {r['key']}, {r['from']}")
        seen.add(r['key'])
        e = by_key.get(r['key'])
        if not e:
            errors.append(f"(1) {r['from']}: no entry for the open condition {r['condition'][:60]!r}. Run --sync")
        elif e.get('from') != r['from']:
            errors.append(f"(1) {r['key']}: the entry names {e.get('from')}, and the log names {r['from']}")
    for k, e in by_key.items():
        if k not in seen:
            errors.append(f"(1) {k}: the entry matches no open condition in the log. Run --sync")
    for e in entries:
        k, kind, st = e.get('key'), e.get('kind'), e.get('test_traffic')
        # (2)
        if not e.get('component'):
            errors.append(f'(2) {k}: names no component')
        if kind not in KINDS:
            errors.append(f"(2) {k}: kind {kind!r} is not one of {', '.join(KINDS)}")
        if st not in standings:
            errors.append(f'(2) {k}: test traffic standing {st!r} is not one the register defines')
        if (st == 'no component') != (kind == 'decide'):
            errors.append(f'(2) {k}: only a decide condition has the standing "no component", and every decide condition has it')
        # (3)
        if st in ('carries', 'none') and not e.get('record'):
            errors.append(f'(3) {k}: the standing {st!r} must cite the record that shows it')
        if st == 'carries' and kind in ('confirm', 'build'):
            found, stopped, told = (day(e[f]) if e.get(f) else None for f in ('found', 'stopped', 'reported'))
            if not found or stopped != found or told != found:
                errors.append(f'(3) {k}: the component carries test traffic with its condition open, and the entry does not show it stopped and reported that day')
        # (6)
        if kind in ('confirm', 'build') and r3.get('due') and day(r3['due']) <= clock:
            if e.get('production') is False:
                if not e.get('why'):
                    errors.append(f'(6) {k}: a component that will not carry production traffic says why')
            elif e.get('tier') not in TIERS:
                errors.append(f"(6) {k}: names no tier, one of {', '.join(TIERS)}")
            else:
                it = poam.get(e.get('poam'))
                ref = str((it or {}).get('source', {}).get('ref', ''))
                if not it or it.get('status') == 'Completed' or r3.get('finding') not in ref \
                        or TIERS[e['tier']].lower() not in ref.lower():
                    errors.append(f"(6) {k}: needs an open POA&M item for its tier that cites {r3.get('finding')}, not {e.get('poam')}")
    # (4)
    for d in reg.get('delivered') or []:
        if not d.get('record') or not d.get('date') or day(d['date']) > clock:
            errors.append('(4) each delivery needs its record and a date on or before the clock')
    return errors


def page(reg, rows):
    by_key = {e['key']: e for e in reg.get('conditions') or []}
    standings = reg.get('standings') or {}
    count = {}
    for r in rows:
        st = (by_key.get(r['key']) or {}).get('test_traffic', 'not listed')
        count[st] = count.get(st, 0) + 1
    last = (reg.get('delivered') or [{}])[-1]
    label = {'carries': 'shown carrying test traffic', 'none': 'shown carrying none', 'not shown': 'with no record of their standing',
             'no component': 'naming no component'}
    L = [f"**{len(rows)} open conditions.** " + ', '.join(f'{count[s]} {label.get(s, s)}' for s in [*standings, 'not listed'] if s in count) + '.',
         f"Last sent to the AO on {last.get('date', 'not yet')}.", '',
         '| Standing | What it means |', '|---|---|'] + [f'| {s} | {m} |' for s, m in standings.items()]
    L += ['', 'The conditions run in order of mission criticality: flight safety and keys first, then mission data, then those '
          'that will carry no production traffic or name no component. Each POA&M item holds its tier\'s live confirmations.', '',
          '| Rank | From | Condition | Owner | Due | Component | Kind | Test traffic | Tier | POA&M |', '|---|---|---|---|---|---|---|---|---|---|']
    order = {t: n for n, t in enumerate(TIERS)}

    def rank(r):
        e = by_key.get(r['key']) or {}
        return order.get(e.get('tier'), len(order)) if e.get('production') is not False else len(order)
    for n, r in enumerate(sorted(rows, key=rank), 1):
        e = by_key.get(r['key']) or {}
        st = e.get('test_traffic', 'not listed')
        if e.get('record'):
            st += f", from {e['record']}"
        tier = 'No production traffic' if e.get('production') is False else TIERS.get(e.get('tier'), 'None')
        L.append(f"| {n} | {r['from']} | {r['condition']} | {r['owner']} | {r['due']} | {e.get('component') or 'Not listed'} | "
                 f"{(e.get('kind') or 'not listed').capitalize()} | {st} | {tier} | {e.get('poam') or 'None'} |")
    return '\n'.join(L)


def write(text, reg, rows):
    nl = '\r\n' if '\r\n' in text else '\n'
    body = page(reg, rows).replace('\n', nl)
    return re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: nl.join([START, body, END]), text, flags=re.S)


def sync(reg, rows):
    """Add an empty entry for each new open condition, drop entries whose condition closed,
    and follow a deciding entry's ID once the coordinator fills it in."""
    by_key = {e['key']: e for e in reg.get('conditions') or []}
    out = []
    for r in rows:
        e = by_key.get(r['key']) or {'key': r['key'], 'component': None, 'kind': None, 'test_traffic': 'not shown'}
        e['from'] = r['from']
        out.append(e)
    return out


def dump(reg, path):
    head = open(path, encoding='utf-8').read().split('\nconditions:\n')[0]
    lines = ['conditions:']
    for e in reg['conditions']:
        lines.append(f"  - key: '{e['key']}'")
        for f in ('from', 'component', 'kind', 'test_traffic', 'record', 'found', 'stopped', 'reported', 'production', 'why', 'tier', 'poam', 'note'):
            if f in e and (e[f] is not None or f == 'component'):
                v = e[f]
                text = f in ('component', 'note', 'record', 'why')
                lines.append(f'    {f}: ' + ('null' if v is None else json.dumps(str(v), ensure_ascii=False) if text else str(v).lower() if isinstance(v, bool) else str(v)))
    open(path, 'w', encoding='utf-8', newline='\n').write(head + '\n' + '\n'.join(lines) + '\n')


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    reg_path = args[0] if args else REGISTER
    log_path = args[1] if len(args) > 1 else LOG
    reg = yaml.safe_load(open(reg_path, encoding='utf-8'))
    rows = open_conditions(open(log_path, encoding='utf-8').read())
    if '--sync' in sys.argv:
        reg['conditions'] = sync(reg, rows)
        dump(reg, reg_path)
        print(f'Synced {len(rows)} open conditions into the register')
        sys.exit(0)
    old = open(PAGE, encoding='utf-8', newline='').read()
    new = write(old, reg, rows)
    if '--check' in sys.argv:
        clock = day(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
        errs = check(reg, rows, clock)
        if '--no-page' not in sys.argv:
            if START not in old:
                errs.append('(5) the Open Board Conditions page has no markers')
            elif new != old:
                errs.append('(5) the Open Board Conditions page is out of date. Run python tools/authorization/board_conditions.py')
        if errs:
            sys.exit('Open board conditions check failed:\n  ' + '\n  '.join(errs))
        shown = sum(e['test_traffic'] not in ('not shown', 'no component') for e in reg['conditions'])
        print(f'Open board conditions: {len(rows)} listed with their components, {shown} with a test traffic standing a record shows, '
              f"none carrying test traffic with its condition open")
    else:
        open(PAGE, 'w', encoding='utf-8', newline='').write(new)
        print(f'Wrote {len(rows)} open conditions to the Open Board Conditions page')
