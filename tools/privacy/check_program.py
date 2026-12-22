"""Check KESTREL's privacy program record. CO-4.1.1 to CO-4.1.4.

The rules, from the Privacy Program Charter and Policy:
  (1) The charter is approved, names the accountable official, sets the Privacy Overlay
      tier the CCSD sets, and bars First Amendment collection. CO-4.1.1.
  (2) The privacy officer holds a current appointment letter in the appointment register,
      signed by the program manager, with stated time and decisions. CO-4.1.2.
  (3) The inventory makes exactly one system the record of each PIA collection, holds no
      collection the PIA lacks, and sends records only to systems it lists or to parties
      the PIA names. Each record's steward is the one the charter names. CO-4.1.1.
  (4) The role-based privacy curriculum exists and is owned by the privacy officer.
  (5) The request type carries the disposition and the systems notified, and promises
      acknowledgment within 10 working days. Every logged request names known records and
      their system of record, was acknowledged in time, and was closed after it was
      received. An approved correction reached every system the record's system sends it
      to, and a request not approved gives its reason. CO-4.1.3.
  (6) The program is reviewed each year from the charter's approval, and each review
      covers everything the record lists. CO-4.1.4.

A date still reading DATE-PENDING counts as the demo clock until the coordinator records it.
Run from the repository root: python tools/privacy/check_program.py [program.yaml]
"""
import datetime, json, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def day(v, clock):
    if str(v).strip() == 'DATE-PENDING':
        return clock
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def working_days(a, b):
    return sum(1 for n in range(1, (b - a).days + 1) if (a + datetime.timedelta(days=n)).weekday() < 5)


def load_sources():
    read = lambda *p: open(os.path.join(ROOT, *p), encoding='utf-8').read()
    return dict(
        pia=yaml.safe_load(read('tools', 'privacy', 'pia.yaml')),
        letters=yaml.safe_load(read('tools', 'appointments', 'register.yaml'))['letters'],
        training=yaml.safe_load(read('infra', 'identity', 'training.yaml')),
        charter=' '.join(read('tools', 'github', 'wiki', 'Privacy-Program-Charter-and-Policy.md').split()),
        ccsd=read('docs', '02-ccsd.md'),
        clock=datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']))


def check(p, src):
    errors, clock = [], src['clock']
    ch = p.get('charter') or {}
    # (1) The charter.
    if not ch.get('approved_by') or not ch.get('decision') or not ch.get('approved') or not ch.get('accountable_official'):
        errors.append('(1) the charter names no approval, decision, date, or accountable official')
    if not re.search(rf"Privacy Overlay[^.]*{ch.get('overlay_tier')}", src['ccsd']) or f"Privacy Overlay's {ch.get('overlay_tier')} tier" not in src['charter']:
        errors.append(f"(1) the Privacy Overlay tier {ch.get('overlay_tier')} is not the one the CCSD and the charter set")
    if not ch.get('first_amendment_bar') or 'First Amendment' not in src['charter']:
        errors.append('(1) the policy must bar collection that describes how anyone exercises First Amendment rights')
    # (2) The official.
    o = p.get('official') or {}
    letter = next((l for l in src['letters'] if l.get('id') == o.get('letter')), None)
    if not letter or letter.get('role') != 'Privacy officer' or letter.get('holder') != o.get('holder') \
            or letter.get('status') != 'current' or letter.get('signed_by') != 'program manager':
        errors.append(f"(2) the privacy officer's letter {o.get('letter')} is not a current Privacy officer letter for {o.get('holder')} signed by the program manager")
    if not o.get('time') or not o.get('decides') or o.get('reports_to') != ch.get('accountable_official'):
        errors.append('(2) the privacy officer has no stated time or decisions, or does not report to the accountable official')
    # (3) The inventory.
    cols = {c['id']: c for c in src['pia']['collections']}
    inv = {s.get('id'): s for s in p.get('inventory') or []}
    outside = p.get('outside_recipients') or {}
    for cid, c in cols.items():
        holders = [s['id'] for s in inv.values() if cid in (s.get('record_of') or [])]
        if len(holders) != 1:
            errors.append(f'(3) {cid} has {len(holders)} systems of record, not one')
        stewards = re.findall(rf"\| {re.escape(c['name'])} \| ([^|]+?) \|", src['charter'])
        for h in holders:
            if not stewards or not stewards[-1].startswith(inv[h].get('steward', '?')):
                errors.append(f"(3) {h}'s steward for {cid} is not the one the charter names")
    for sid, s in inv.items():
        if not s.get('steward') or not s.get('collections'):
            errors.append(f'(3) {sid} names no steward or collection')
        for cid in s.get('collections') or []:
            if cid not in cols:
                errors.append(f'(3) {sid} holds {cid}, which the PIA does not assess')
        for cid in s.get('record_of') or []:
            if cid not in (s.get('collections') or []):
                errors.append(f'(3) {sid} is the record of {cid} but does not hold it')
        for r in s.get('recipients') or []:
            if r in inv:
                continue
            shared = ' '.join(x for cid in s.get('collections') or [] for x in cols.get(cid, {}).get('shared_with') or [])
            if r not in outside or outside[r] not in shared:
                errors.append(f'(3) {sid} sends records to {r}, which is neither an inventory system nor a party the PIA names')
    # (4) Training.
    cur = next((c for c in src['training'].get('curricula') or [] if c.get('id') == 'privacy-handling'), None)
    if not cur or cur.get('owner') != 'Program Office (privacy officer)':
        errors.append('(4) the role-based privacy curriculum is missing or not owned by the privacy officer')
    # (5) Requests.
    rq = p.get('requests') or {}
    if not {'Disposition', 'Systems notified'} <= set(rq.get('fields') or []) or rq.get('acknowledge_working_days', 99) > 10 \
            or rq.get('adjudicator') != 'privacy officer' or rq.get('request_type', '') not in src['charter']:
        errors.append('(5) the request type must record the disposition and systems notified, acknowledge within 10 working days, '
                      'go to the privacy officer on dispute, and be named in the charter')
    for e in rq.get('log') or []:
        eid = e.get('id')
        sor = inv.get(e.get('system_of_record'))
        if e.get('kind') not in (rq.get('kinds') or []) or not sor or not set(e.get('records') or []) <= set(sor.get('record_of') or []) or not e.get('records'):
            errors.append(f'(5) {eid} names an unknown kind, or records whose system of record it does not name')
            continue
        rec, ack = day(e.get('received'), clock), day(e.get('acknowledged'), clock)
        if working_days(rec, ack) > rq.get('acknowledge_working_days', 10) or ack < rec or max(rec, ack) > clock:
            errors.append(f'(5) {eid} was not acknowledged within {rq.get("acknowledge_working_days")} working days, or is dated after the clock')
        if e.get('closed') and day(e['closed'], clock) < rec:
            errors.append(f'(5) {eid} closed before it was received')
        if e.get('disposition') == 'approved' and e['kind'] != 'access':
            owed = {r for r in sor.get('recipients') or [] if r in inv and set(e['records']) & set(inv[r].get('collections') or [])}
            if not owed <= set(e.get('propagated_to') or []):
                errors.append(f"(5) {eid} was approved but never reached {sorted(owed - set(e.get('propagated_to') or []))}")
        elif e.get('disposition') != 'approved' and not e.get('reason'):
            errors.append(f'(5) {eid} was not approved and gives no reason')
        if e.get('disposition') == 'disputed' and e.get('adjudicated_by') != rq.get('adjudicator'):
            errors.append(f'(5) {eid} is disputed and was not adjudicated by the privacy officer')
    # (6) Reviews.
    rv = p.get('reviews') or {}
    log = rv.get('log') or []
    last = max([day(x['date'], clock) for x in log] or [day(ch.get('approved'), clock)])
    if rv.get('cadence') != 'Periodic (Annual)' or (clock - last).days > 365:
        errors.append('(6) the program has not been reviewed within a year of its approval or its last review')
    for x in log:
        if set(rv.get('covers') or []) - set(x.get('covered') or []) or day(x['date'], clock) > clock:
            errors.append(f"(6) the review of {x.get('date')} skipped part of the program or is after the clock")
    return errors


if __name__ == '__main__':
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'program.yaml')
    p = yaml.safe_load(open(path, encoding='utf-8'))
    errors = check(p, load_sources())
    if errors:
        sys.exit('Privacy program check failed:\n  ' + '\n  '.join(errors))
    print(f"Privacy program: {len(p['inventory'])} systems of personal information, each record with one steward, "
          f"{len(p['requests']['log'])} logged request(s), and the annual review current")
