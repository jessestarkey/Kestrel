"""Propose removing unused permissions, and remove the undecided. ID-1.7.3, under AMP Section 5.

Reads three exports from Splunk, each a CSV, and the rules in entitlements.yaml's
permissions_management block:
  memberships.csv   account, bundle, granted, last_used        (bundle membership)
  assignments.csv   principal, role, scope, granted, last_used (Azure role assignment)
  decisions.csv     kind, who, what, proposed, decision        (approvers' decisions)

A grant is unused when nothing used it for unused_days, or, if it never was used, when it
is older than new_grace_days plus unused_days. Each unused grant becomes a proposal to its
bundle's approver, or for a cloud role to the owning team lead. A proposal kept by its
approver is not raised again for unused_days. One still undecided after decision_days is
removed, through the Access Request's removal. Break-glass accounts are never proposed,
and privileged roles are held just in time under roles.yaml, so they never appear here.

Run from the repository root:
    python infra/identity/right_size.py --as-of DATE memberships.csv assignments.csv decisions.csv
"""
import argparse, csv, datetime as dt, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def day(v):
    return dt.date.fromisoformat(v) if v else None


def rules():
    pm = yaml.safe_load(open(os.path.join(HERE, 'entitlements.yaml'), encoding='utf-8'))['permissions_management']
    bg = yaml.safe_load(open(os.path.join(HERE, 'break-glass.yaml'), encoding='utf-8'))
    accounts = {x for s in bg['sets'] for a in s.get('accounts', []) for x in (a['id'], a.get('upn')) if x}
    return pm, accounts


def unused(granted, last_used, as_of, pm):
    if last_used:
        return (as_of - last_used).days >= pm['unused_days']
    return (as_of - granted).days >= pm['unused_days'] + pm['new_grace_days']


def analyze(memberships, assignments, decisions, as_of, pm, break_glass):
    """Return the actions for the day: each a dict with action propose or remove."""
    decided = {}
    for d in decisions:
        decided[(d['kind'], d['who'], d['what'])] = (day(d['proposed']), d.get('decision', '').strip())
    out = []
    grants = [('bundle', m['account'], m['bundle'], day(m['granted']), day(m.get('last_used'))) for m in memberships]
    grants += [('cloud_role', a['principal'], f"{a['role']} at {a['scope']}", day(a['granted']), day(a.get('last_used'))) for a in assignments]
    for kind, who, what, granted, last in grants:
        if who in break_glass or not unused(granted, last, as_of, pm):
            continue
        proposed, decision = decided.get((kind, who, what), (None, ''))
        if decision == 'remove':
            out.append({'action': 'remove', 'kind': kind, 'who': who, 'what': what, 'why': 'the approver decided to remove it'})
        elif decision == 'keep' and (as_of - proposed).days < pm['unused_days']:
            continue
        elif proposed and decision == '' and (as_of - proposed).days > pm['decision_days']:
            out.append({'action': 'remove', 'kind': kind, 'who': who, 'what': what,
                        'why': f'no decision within {pm["decision_days"]} days of the proposal on {proposed}'})
        elif not proposed or decision == 'keep':
            out.append({'action': 'propose', 'kind': kind, 'who': who, 'what': what,
                        'why': f'unused since {last or "it was granted on " + str(granted)}'})
    return out


def read(path):
    return list(csv.DictReader(open(path, encoding='utf-8'))) if path and os.path.exists(path) else []


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument('--as-of', required=True)
    p.add_argument('memberships')
    p.add_argument('assignments')
    p.add_argument('decisions')
    a = p.parse_args(argv)
    pm, bg = rules()
    acts = analyze(read(a.memberships), read(a.assignments), read(a.decisions), day(a.as_of), pm, bg)
    for x in acts:
        print(f"{x['action']}: {x['kind']} {x['what']} for {x['who']}, {x['why']}")
    print(f"{sum(x['action'] == 'propose' for x in acts)} proposed, {sum(x['action'] == 'remove' for x in acts)} to remove")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
