"""Decide what each person's training record means for their access. GV-2.3.1, GV-2.3.3,
and GV-2.3.4, under the Security Awareness and Training Procedures and
infra/identity/training.yaml.

enforce-training.yml passes the access roster, which is every account in the directory
carrying a DoD ID number outside the Disabled OU, and the verified completion records
from the service desk. The decisions are:
  remind          a required course falls due within a reminder window
  suspend         a required course has lapsed, or was never completed, on an enabled
                  account that is not Tier 0
  tier0           the same, on a Tier 0 account, which only the Tier 0 administrators disable
  restore         an account on training hold whose every required course is now current
  never_enrolled  an anchored account with no completion record at all, so the person
                  never reached the learning platform's roster

What a person must hold follows from their status, their bundles, and their privileged
tiers. The account's own creation is gated separately, with --gate.

Usage:
  python training_status.py input.json                 (prints the decisions as JSON)
  python training_status.py --gate input.json          (exit 1 unless the gate passes)
The gate input holds now, the person's account entry, and their completions. With a
bundle named, it also requires that bundle's curricula, for an Access Request.
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'training.yaml'), encoding='utf-8'))
EXEMPT = {e['status'] for e in REG['baseline_exempt']}
COURSES = {c['id']: c for c in REG['courses'] + REG['curricula']}


def add_months(day, months):
    y, m = divmod(day.month - 1 + months, 12)
    d = day.replace(year=day.year + y, month=m + 1, day=1)
    nxt = d.replace(year=d.year + (d.month == 12), month=d.month % 12 + 1)
    return d.replace(day=min(day.day, (nxt - dt.timedelta(days=1)).day))


def required(account, bundle=None):
    """The courses and curricula this account must hold, in register order."""
    bundles = set(account.get('bundles', [])) | ({bundle} if bundle else set())
    tiers = set(account.get('privileged_tiers', []))
    # A course taken before a role binds only once the account holds a role, so an
    # account enabled with sign-in alone has time to reach the training page.
    roles = bool(bundles or tiers)
    out = [] if account.get('affiliation') in EXEMPT else \
        [c['id'] for c in REG['courses'] if c['before'] == 'account' or roles]
    for c in REG['curricula']:
        a = c['applies_to']
        if bundles & set(a.get('bundles', [])) or tiers & set(a.get('privileged_tiers', [])):
            out.append(c['id'])
    return out


def latest(completions, anchor):
    """The latest verified completion date of each course for one person."""
    out = {}
    for c in completions:
        if str(c['dod_id']) == str(anchor) and c.get('verified'):
            day = dt.date.fromisoformat(c['completed'])
            out[c['course']] = max(out.get(c['course'], day), day)
    return out


def due(course, done):
    """The last day a completion stays current, or None if it was never completed."""
    return add_months(done, COURSES[course]['cycle_months']) if done else None


def gate(data, bundle=None):
    """What blocks an account's enablement, or a bundle's provisioning, as a list."""
    today = dt.date.fromisoformat(data['now'][:10])
    have = latest(data['completions'], data['account']['dod_id'])
    stage = 'role' if bundle else 'account'
    missing = []
    for course in required(data['account'], bundle):
        if stage == 'account' and COURSES[course]['before'] != 'account':
            continue
        d = due(course, have.get(course))
        if d is None or today > d:
            missing.append(course)
    return missing


def decide(data):
    today = dt.date.fromisoformat(data['now'][:10])
    windows = sorted(REG['notices']['remind_days_before'])
    out = {k: [] for k in ('remind', 'suspend', 'tier0', 'restore', 'never_enrolled')}
    stamp = REG['enforcement']['hold_stamp']
    for a in data['accounts']:
        have = latest(data['completions'], a['dod_id'])
        if not have and not any(str(c['dod_id']) == str(a['dod_id']) for c in data['completions']):
            out['never_enrolled'].append({'sam': a['sam'], 'dod_id': a['dod_id']})
        lapsed = []
        for course in required(a):
            d = due(course, have.get(course))
            if d is None or today > d + dt.timedelta(days=REG['enforcement']['grace_days']):
                lapsed.append(course)
                continue
            left = (d - today).days
            if left in windows:
                out['remind'].append({'sam': a['sam'], 'dod_id': a['dod_id'], 'course': course, 'due': d.isoformat()})
        on_hold = str(a.get('description', '')).startswith(stamp)
        if lapsed and a['enabled']:
            entry = {'sam': a['sam'], 'dod_id': a['dod_id'], 'courses': lapsed}
            out['tier0' if a.get('tier0') else 'suspend'].append(entry)
        elif not lapsed and on_hold and not a['enabled'] and not a.get('tier0'):
            out['restore'].append({'sam': a['sam'], 'dod_id': a['dod_id']})
    return out


def from_issues(issues, fields):
    """Completion records from resolved Training Completion requests, which IT Operations
    resolves only after verifying the certificate, so each one counts as verified."""
    out = []
    for i in issues:
        f = i['fields']
        course = f.get(fields['course'])
        out.append({'dod_id': f.get(fields['dod_id']), 'completed': f.get(fields['completed']), 'verified': True,
                    'course': course.get('value') if isinstance(course, dict) else course})
    return out


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if x != '--gate']
    data = json.load(open(args[0], encoding='utf-8'))
    if 'issues' in data:
        data['completions'] = from_issues(data.pop('issues'), data.pop('jira_fields'))
    if '--gate' in sys.argv:
        missing = gate(data, data.get('bundle'))
        print(json.dumps({'missing': missing}))
        sys.exit(1 if missing else 0)
    print(json.dumps(decide(data), indent=1))
