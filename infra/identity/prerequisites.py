"""Decide who is reminded, held, or released for the access prerequisites. GV-2.4.2 and
GV-2.4.3, under Governance Program Charter Section 7 and infra/identity/prerequisites.yaml.

verify-prerequisites.yml passes the date, each prerequisite's current version and the
date it took effect, and every marked account with its records and holds. A person's
accounts share a DoD ID number, or a vendor's one account stands alone. The decisions are:
  remind   a record falls due in one of the reminder intervals
  hold     a record is missing, unreadable, or past due, so every account the person
           holds is disabled and carries the prerequisite's hold (a Tier 0 account is
           left to a Tier 0 task)
  release  a held prerequisite is met again, so its hold clears, and the account is
           re-enabled when no other hold remains
  refer    a hold has lasted the referral period, so the ISSO refers it
  invalid  a record that does not read as "<version>;<date>;<request>"

Only a person with an enabled account, or a held one, is considered, so an account staged
for enrollment or disabled on departure is never reminded or held.

Usage: python prerequisites.py input.json   (prints the decisions as JSON)
"""
import datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'prerequisites.yaml'), encoding='utf-8'))
RECORD = re.compile(r'^([^;]+);(\d{4}-\d{2}-\d{2});([A-Z]+-\d+)$')
HOLD = re.compile(r'^([a-z0-9-]+):(\d{4}-\d{2}-\d{2})$')


def day(v):
    try:
        return dt.date.fromisoformat(str(v))
    except ValueError:
        return None


def parse_record(text):
    m = RECORD.match(str(text or ''))
    if not m or not day(m.group(2)):
        return None
    return {'version': m.group(1), 'signed': day(m.group(2)), 'request': m.group(3)}


def parse_holds(text):
    """The account's holds as {name: date}, from "name:date name:date"."""
    out = {}
    for token in str(text or '').split():
        m = HOLD.match(token)
        if m:
            out[m.group(1)] = day(m.group(2))
    return out


def due_date(rec, p, current):
    """When a record falls due: a year after signing, or sooner for a superseded version."""
    due = rec['signed'] + dt.timedelta(days=p['every_days'])
    effective = day(current.get('effective'))
    if rec['version'] != str(current.get('version')) and effective:
        due = min(due, effective + dt.timedelta(days=p['revision_days']))
    return due


def decide(data):
    today = dt.date.fromisoformat(data['now'])
    referral = REG['escalation']['held_referral_days']
    out = {k: [] for k in ('remind', 'hold', 'release', 'refer', 'invalid')}
    people = {}
    for a in data['accounts']:
        people.setdefault(a.get('dod_id') or a['sam'], []).append(a)

    for person, accts in people.items():
        holds = {a['sam']: parse_holds(a.get('holds')) for a in accts}
        if not any(a['enabled'] for a in accts) and not any(holds.values()):
            continue
        # Records live on the person's user account. A tier account shares its anchor and
        # follows the person's record.
        users = [a for a in accts if not a.get('tier0')] or accts
        cleared = {}
        for p in REG['prerequisites']:
            current = data['current'][p['id']]
            recs = []
            for a in users:
                raw = (a.get('records') or {}).get(p['id'])
                rec = parse_record(raw)
                if raw and not rec:
                    out['invalid'].append({'sam': a['sam'], 'prerequisite': p['id'], 'record': raw})
                if rec:
                    recs.append(rec)
            rec = max(recs, key=lambda r: r['signed']) if recs else None
            due = due_date(rec, p, current) if rec else today - dt.timedelta(days=1)
            left = (due - today).days
            if left < 0:
                reason = (f"{p['title']} due {due.isoformat()}, last signed {rec['signed'].isoformat()} for version {rec['version']}"
                          if rec else f"no {p['title'].lower()} on record")
                for a in accts:
                    if p['id'] not in holds[a['sam']]:
                        out['hold'].append({'sam': a['sam'], 'person': person, 'tier0': bool(a.get('tier0')),
                                            'hold': p['id'], 'reason': reason})
                    elif (today - holds[a['sam']][p['id']]).days == referral:
                        out['refer'].append({'sam': a['sam'], 'person': person, 'hold': p['id'],
                                             'since': holds[a['sam']][p['id']].isoformat()})
                continue
            if left in p['remind_days'] and any(a['enabled'] for a in users):
                out['remind'].append({'sam': users[0]['sam'], 'person': person, 'prerequisite': p['id'],
                                      'due': due.isoformat(), 'days_left': left})
            for a in accts:
                if p['id'] in holds[a['sam']]:
                    cleared.setdefault(a['sam'], set()).add(p['id'])
        # One release per account, so two holds clearing on one day leave nothing behind.
        # A violation hold is no prerequisite, so it stays until the ISSM clears it.
        for a in accts:
            if a['sam'] in cleared:
                rest = sorted(set(holds[a['sam']]) - cleared[a['sam']])
                out['release'].append({'sam': a['sam'], 'person': person, 'tier0': bool(a.get('tier0')),
                                       'cleared': sorted(cleared[a['sam']]),
                                       'remaining': ' '.join(f"{h}:{holds[a['sam']][h].isoformat()}" for h in rest),
                                       'enable': not rest})
    return out


if __name__ == '__main__':
    print(json.dumps(decide(json.load(open(sys.argv[1], encoding='utf-8'))), indent=1))
