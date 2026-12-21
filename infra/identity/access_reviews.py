"""Turn access review results into records, verify removals, and escalate late reviewers.
ID-1.9.4 to ID-1.9.6, under AMP Section 6 and infra/identity/access-reviews.yaml.

Three commands, each reading exports a person or a job has already taken:

  record CAMPAIGN INSTANCE OPENED CLOSED DECISIONS OUT
      Builds a campaign instance's record from Microsoft Graph's decision items for each
      of its reviews (a JSON list of {"value": [...]} pages, or one page). Every Deny and
      every item left NotReviewed becomes a removal awaiting its service desk ticket.
  verify RECORD MEMBERSHIP
      Reads a membership export ({entitlement: [subject, ...]}) taken after IT Operations
      applied the removals, and marks each removal verified once its subject is gone.
      Exits 1 if any subject still holds the access.
  escalate PENDING TODAY
      Reads the playbook's rows, each pairing a review definition and its open instance
      with Graph's count of undecided items, and prints the reminders and escalations the register's
      schedule calls for that day, as JSON for the playbook to send.

Run from the repository root: python infra/identity/access_reviews.py <command> ...
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTER = os.path.join(HERE, 'access-reviews.yaml')
DECISIONS = {'Approve': 'keep', 'Deny': 'revoke', 'NotReviewed': 'not-reviewed', 'DontKnow': 'not-reviewed'}


def load_register(path=REGISTER):
    return yaml.safe_load(open(path, encoding='utf-8'))


def items(pages):
    """Every decision item, from one Graph page or a list of them."""
    pages = pages if isinstance(pages, list) else [pages]
    return [i for p in pages for i in p.get('value', [])]


def who(identity):
    return (identity or {}).get('userPrincipalName') or (identity or {}).get('displayName') or ''


def build_record(campaign, instance, opened, closed, pages):
    decisions, removals = [], []
    for i in items(pages):
        d = DECISIONS.get(i.get('decision'), 'not-reviewed')
        row = {'subject': who(i.get('principal')), 'entitlement': (i.get('resource') or {}).get('displayName', ''),
               'reviewer': who(i.get('reviewedBy')), 'decision': d, 'justification': i.get('justification') or ''}
        decisions.append(row)
        if d != 'keep':
            removals.append({'subject': row['subject'], 'entitlement': row['entitlement'], 'ticket': '', 'applied': None, 'verified': False})
    decisions.sort(key=lambda r: (r['entitlement'], r['subject']))
    removals.sort(key=lambda r: (r['entitlement'], r['subject']))
    return {'campaign': campaign, 'instance': instance, 'opened': opened, 'closed': closed,
            'decisions': decisions, 'removals': removals}


def verify(record, membership):
    """Mark each applied removal verified when its subject no longer holds the access.
    Returns the removals whose subject still holds it."""
    still = []
    for r in record.get('removals', []):
        if r['subject'] in membership.get(r['entitlement'], []):
            r['verified'] = False
            still.append(r)
        elif r.get('applied'):
            r['verified'] = True
    return still


def pending_rows(raw):
    """One row per open instance, from escalate-access-reviews.yml's pairs of
    [[definition loop result, instance], decisions page]."""
    rows = []
    for (defn, inst), page in raw:
        d = defn['item']
        desc = dict(w.split('=', 1) for w in d.get('descriptionForAdmins', '').split() if '=' in w)
        rows.append({'campaign': desc.get('campaign'), 'reviewer_group': desc.get('reviewers'), 'scope': d['displayName'],
                     'opened': inst['startDateTime'][:10], 'pending': page.get('@odata.count', 0)})
    return rows


def escalations(pending, today, register=None):
    """The reminders and escalations due today. An instance with nothing pending gets none,
    since Entra ID's own halfway reminder already reaches every reviewer."""
    reg = register or load_register()
    groups = reg['reviewer_groups']
    out = []
    for p in pending:
        if not p.get('pending'):
            continue
        day = (today - dt.date.fromisoformat(str(p['opened']))).days
        for step in reg['reminders']['schedule']:
            if step['day'] != day:
                continue
            if step['to'] == 'reviewer':
                to = groups[p['reviewer_group']]['group']
            elif step['to'] == 'escalation contact':
                to = groups[groups[p['reviewer_group']]['escalate_to']]['group']
            else:
                to = groups[step['to']]['group']
            out.append({'campaign': p['campaign'], 'scope': p['scope'], 'reviewer': groups[p['reviewer_group']]['group'],
                        'pending': p['pending'], 'action': step['action'], 'to': to,
                        'closes': str(dt.date.fromisoformat(str(p['opened'])) + dt.timedelta(days=reg['defaults']['duration_days']))})
    return out


def main(argv):
    if len(argv) >= 8 and argv[1] == 'record':
        _, _, campaign, instance, opened, closed, src, out = argv[:8]
        rec = build_record(campaign, instance, dt.date.fromisoformat(opened), dt.date.fromisoformat(closed),
                           json.load(open(src, encoding='utf-8')))
        with open(out, 'w', encoding='utf-8', newline='') as f:
            yaml.safe_dump(rec, f, sort_keys=False)
        print(f"{len(rec['decisions'])} decisions, {len(rec['removals'])} removals for IT Operations")
        return 0
    if len(argv) >= 4 and argv[1] == 'verify':
        rec = yaml.safe_load(open(argv[2], encoding='utf-8'))
        still = verify(rec, json.load(open(argv[3], encoding='utf-8')))
        with open(argv[2], 'w', encoding='utf-8', newline='') as f:
            yaml.safe_dump(rec, f, sort_keys=False)
        for r in still:
            print(f"{r['subject']} still holds {r['entitlement']}")
        return 1 if still else 0
    if len(argv) == 4 and argv[1] == 'escalate':
        rows = pending_rows(json.load(open(argv[2], encoding='utf-8')))
        print(json.dumps(escalations(rows, dt.date.fromisoformat(argv[3])), indent=1))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
