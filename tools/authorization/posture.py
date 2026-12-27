"""Keep the authorization posture current from continuous monitoring. GV-5.10.1, under
Ongoing Authorization Section 3.

The posture answers one question between decisions: does each condition of the
authorization, and each control the decision rested on, still hold? It reads what the
Compliance focus area's monitoring already produces and recomputes none of it:
  conditions  each condition of the authorization in force, from ato.yaml since the ATO
              decision of 2030-08-30 and from iatt.yaml before it, with the POA&M item it rests on, that item's
              next milestone and scheduled completion, and the margin in days between the
              item's completion and the condition's due date
  controls    each control the decision rested on, which is every SCTM control KESTREL
              implements in whole or in part, with its open POA&M items, its open risk
              register entries, its open compliance findings through their POA&M items,
              and the date its newest evidence stays current until, as freshness.py sets it
The posture flags a control that touches the basis: one with an open POA&M item, an open
risk above its tolerance tier, or no evidence record at all. A
flag is a question for the ISSM, who judges under the trigger criteria whether it is a
reauthorization trigger, a status report entry, or neither.

The lookups render.py writes for the authorization posture dashboard come from rows()
here, so the dashboard and the Ongoing Authorization page cannot disagree. Neither holds
a clock-dependent value: the dashboard counts days against now() itself.

The rules --check holds:
  (1) Every condition names an owner and a due date. One that rests on a POA&M item names
      an item in the POA&M, and a closed condition's item is complete.
  (2) An open condition whose item finishes after the condition is due, or whose item is
      delayed, is shown at risk, never on track.
  (3) The posture section of the Ongoing Authorization page is the one this file writes.
  (4) The authorization posture dashboard reads both lookups and is limited to readers.

Run from the repository root:
    python tools/authorization/posture.py            # write the page section
    python tools/authorization/posture.py --check
"""
import collections, datetime as dt, glob, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
import freshness as F  # noqa: E402
from collect import conmon  # noqa: E402
from links import sctm_status  # noqa: E402

PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Ongoing-Authorization.md')
DASH = os.path.join(ROOT, 'infra', 'splunk', 'dashboards', 'authorization-posture.yaml')
START, END = '<!-- posture:start -->', '<!-- posture:end -->'


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def day(v):
    return None if v in (None, '', 'DATE-PENDING') else v if isinstance(v, dt.date) else dt.date.fromisoformat(str(v))


def records():
    """Every dated evidence record and cycle record, with the controls its README supports.
    A record still awaiting its date is skipped rather than failing the posture."""
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'evidence', '*', '*', '*', '*', 'README.md'))):
        text = open(path, encoding='utf-8').read()
        m = re.search(r'^\| As of \| (\d{4}-\d{2}-\d{2})', text, re.M)
        c = re.search(r'^\| Controls supported \| (.+?) \|$', text, re.M)
        if not m or not c:
            continue
        a = os.path.basename(os.path.dirname(path))
        ctl = [] if c.group(1).startswith('None') else re.findall(r'\b[A-Z]{2}-\d+(?:\(\d+\))?', c.group(1))
        out.append({'activity': a, 'controls': ctl, 'date': m.group(1)})
        for cyc in glob.glob(os.path.join(os.path.dirname(path), '*.md')):
            t = open(cyc, encoding='utf-8').read()
            p = re.search(r'^\| Performed \| (\d{4}-\d{2}-\d{2})', t, re.M)
            if os.path.basename(cyc) != 'README.md' and re.search(r'^\| Cycle \|', t, re.M) and p:
                out.append({'activity': a, 'controls': ctl, 'date': p.group(1)})
    return out


def sources():
    ato = os.path.join(ROOT, 'tools', 'authorization', 'ato.yaml')
    return dict(iatt=y('tools', 'authorization', 'iatt.yaml'), ato=y('tools', 'authorization', 'ato.yaml') if os.path.exists(ato) else None,
                poam=y('tools', 'poam', 'poam.yaml').get('items') or [],
                register=y('tools', 'risk', 'register.yaml'), appetite=y('tools', 'risk', 'appetite.yaml'),
                findings=y('infra', 'compliance', 'findings.yaml').get('findings') or [],
                sctm=sctm_status(), records=records(), cadence=conmon())


def authorization(s):
    """The record of the authorization in force: the ATO once decided, the interim one before."""
    return s.get('ato') or s['iatt']


def decided(s):
    a = authorization(s)['decision']
    return a.get('decided') or a['ato_decision']


def conditions(s):
    items = {i['id']: i for i in s['poam']}
    out = []
    for c in authorization(s).get('conditions') or []:
        item = items.get(c.get('poam'))
        nxt = next((m for m in item['milestones'] if not m.get('done')), None) if item else None
        margin = (day(c['due']) - day(item['scheduled_completion'])).days if item and day(c.get('due')) else None
        if c['status'] == 'Closed':
            standing = 'Closed'
        elif margin is not None and margin < 0 or item and item['status'] == 'Delayed':
            standing = 'At risk'
        else:
            standing = 'On track'
        out.append({'id': c['id'], 'condition': c['condition'], 'owner': c.get('owner', ''), 'due': c.get('due', ''), 'status': c['status'],
                    'poam': c.get('poam') or '', 'item_status': item['status'] if item else '',
                    'next_milestone': nxt['action'] if nxt else '', 'next_due': nxt['due'] if nxt else '',
                    'item_completion': item['scheduled_completion'] if item else '', 'margin_days': '' if margin is None else margin,
                    'standing': standing})
    return out


def controls(s):
    """Each control the decision rested on, with what touches it."""
    ato = decided(s)
    tiers = s['appetite']['tiers']
    open_items = collections.defaultdict(list)
    for i in s['poam']:
        if i['status'] != 'Completed':
            for c in i['controls']:
                open_items[c].append(i['id'])
    findings = collections.Counter()
    by_item = {i['id']: i for i in s['poam']}
    for f in s['findings']:
        if f.get('disposition') == 'open' and f.get('poam') in by_item:
            for c in by_item[f['poam']]['controls']:
                findings[c] += 1
    risks, above = collections.defaultdict(list), set()
    for r in s['register'].get('risks') or []:
        if r['status'] == 'closed':
            continue
        t = next((t for t in tiers if set(r.get('ccsd_rows') or []) & set(t['ccsd_rows'])), tiers[-1])
        for c in r['controls']:
            risks[c].append(r['id'])
            if r['rating'] not in t['carried']:
                above.add(c)
    # The day each activity's newest record stays current until. A continuous or
    # event-driven activity has none. The state freshness.py would give is ignored here,
    # since the dashboard judges it against now().
    until = {}
    for r in F.record_state(s['records'], s['cadence'], str(ato), day(ato)):
        for c in r['controls']:
            v = r['due'] or 'continuous'
            if c not in until or until[c] != 'continuous' and (v == 'continuous' or v > until[c]):
                until[c] = v
    out = []
    for c, status in sorted(s['sctm'].items()):
        if status.startswith('Inherited') or 'not applicable' in status or 'removed' in status:
            continue
        valid = until.get(c, '')
        lapses = valid == ''
        touches = [w for w, hit in (('open POA&M item', open_items.get(c)), ('risk above tolerance', c in above),
                                    ('no evidence record', lapses)) if hit]
        out.append({'control': c, 'sctm': status, 'poam': ' '.join(open_items.get(c, [])), 'risks': ' '.join(risks.get(c, [])),
                    'findings': findings.get(c, 0), 'evidence_until': valid or 'none', 'touches': '; '.join(touches) or 'none'})
    return out


def rows():
    s = sources()
    return conditions(s), controls(s)


def section(conds, ctls):
    L = ['**Conditions** (generated from the authorization record and the POA&M):', '',
         '| Condition | Owner | Due | POA&M item | Next milestone | Item completes | Margin in days | Standing |',
         '|---|---|---|---|---|---|---|---|']
    for c in conds:
        nm = f"{c['next_milestone']}, {c['next_due']}" if c['next_milestone'] else 'None'
        L.append(f"| {c['id']} | {c['owner']} | {c['due']} | {c['poam'] or 'None'} | {nm} | {c['item_completion'] or 'Not applicable'} | "
                 f"{c['margin_days'] if c['margin_days'] != '' else 'Not applicable'} | {c['standing']} |")
    flagged = [c for c in ctls if c['touches'] != 'none']
    L += ['', f"**Controls touching the basis** ({len(flagged)} of the {len(ctls)} controls KESTREL implements):", '']
    if flagged:
        L += ['| Control | SCTM | Open POA&M items | Open risks | What touches it |', '|---|---|---|---|---|']
        L += [f"| {c['control']} | {c['sctm']} | {c['poam'] or 'None'} | {c['risks'] or 'None'} | {c['touches'].replace('; ', ', ')} |"
              for c in flagged]
    else:
        L.append('No control the decision rested on is touched.')
    return '\n'.join(L)


def write(text, conds, ctls):
    nl = '\r\n' if '\r\n' in text else '\n'
    body = section(conds, ctls).replace('\n', nl)
    return re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: nl.join([START, body, END]), text, flags=re.S)


def check(s, dash):
    errors = []
    items = {i['id']: i for i in s['poam']}
    for c in authorization(s).get('conditions') or []:
        # (1)
        if not c.get('owner') or not c.get('due'):
            errors.append(f"(1) condition {c['id']} needs an owner and a due date")
        if c.get('poam'):
            if c['poam'] not in items:
                errors.append(f"(1) condition {c['id']} rests on {c['poam']}, which is not in the POA&M")
            elif c['status'] == 'Closed' and items[c['poam']]['status'] != 'Completed':
                errors.append(f"(1) condition {c['id']} is closed, but {c['poam']} is not complete")
    # (2)
    for c in conditions(s):
        late = c['margin_days'] != '' and c['margin_days'] < 0 or c['item_status'] == 'Delayed'
        if c['status'] != 'Closed' and late and c['standing'] != 'At risk':
            errors.append(f"(2) condition {c['id']} is shown {c['standing']}, though its item is delayed or finishes after it is due")
    # (4)
    text = '\n'.join(p.get('search', '') for row in (dash or {}).get('rows') or [] for p in row)
    for lookup in ('kestrel_authorization_conditions', 'kestrel_authorization_controls'):
        if lookup not in text:
            errors.append(f'(4) the authorization posture dashboard does not read {lookup}')
    if dash is not None and not dash.get('readers'):
        errors.append('(4) the authorization posture dashboard must be limited to named readers')
    return errors


if __name__ == '__main__':
    s = sources()
    conds, ctls = conditions(s), controls(s)
    old = open(PAGE, encoding='utf-8', newline='').read()
    new = write(old, conds, ctls)
    if '--check' in sys.argv:
        dash = yaml.safe_load(open(DASH, encoding='utf-8')) if os.path.exists(DASH) else None
        errs = check(s, dash)
        if dash is None:
            errs.append('(4) the authorization posture dashboard is missing')
        if START not in old:
            errs.append('(3) the Ongoing Authorization page has no posture markers')
        elif new != old:
            errs.append('(3) the posture section of the Ongoing Authorization page is out of date. Run python tools/authorization/posture.py')
        if errs:
            sys.exit('Authorization posture check failed:\n  ' + '\n  '.join(errs))
        flagged = sum(c['touches'] != 'none' for c in ctls)
        print(f"Authorization posture: {len(conds)} conditions and {len(ctls)} controls the decision rested on, {flagged} touching the basis")
    else:
        open(PAGE, 'w', encoding='utf-8', newline='').write(new)
        print('Wrote the posture section to the Ongoing Authorization page')
