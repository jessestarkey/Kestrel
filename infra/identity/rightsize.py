"""The grants each non-person entity holds, and when one is idle. ID-3.1.2 and ID-3.2.2.

grants() lists every grant in the non-person entity inventory and every service account
entitlement in npe-governance.yaml. infra/splunk/render.py writes that list as the
kestrel_npe_grants lookup, and the idle grant detection in
infra/splunk/detections/npe-rightsizing.yaml compares it with each entity's last use.

decide() is the same rule in Python, for a usage export pulled by hand or in a test. A
grant unused for longer than the window, and not listed as infrequent, is a finding for
its owning team. A grant with no usage record counts from the day the entity was
registered, so a new grant gets a full window. A finding is overdue once it is
finding_due_days older than the window.

Usage:
    python infra/identity/rightsize.py <usage.json> --as-of YYYY-MM-DD [--report out.json]

usage.json maps each entity name to {"registered": date, "last_used": {grant: date}}.
"""
import argparse, datetime as dt, fnmatch, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))


def grants(inventory, governance):
    """Every grant each entity holds, as entity -> (owner, [grant keys])."""
    out = {}
    for w in inventory['identities']:
        keys = [f"vault:{g['spoke']}/{g['name']}" for g in w.get('vault_grants', [])]
        keys += [f"azure:{r['spoke']}/{r['role']}" for r in w.get('azure_roles', [])]
        keys += [f'graph:{r}' for r in w.get('graph_roles', [])]
        keys += [f'management_group:{r}' for r in w.get('management_group_roles', [])]
        keys += [f'backup:{c}' for c in w.get('backup_grants', [])]
        keys += [f'evidence:{c}' for c in w.get('evidence_grants', [])]
        out[w['name']] = (w['owner'], keys)
    accounts = {a['name']: a for a in inventory['service_accounts']['accounts']}
    for name, ents in governance['service_account_entitlements']['accounts'].items():
        owner = accounts.get(name, {}).get('owner', 'unknown')
        out[name] = (owner, [f"directory:{e['right']}" for e in ents])
    return out


def decide(inventory, governance, usage, as_of):
    """The findings, each a dict with the entity, grant, owner, idle days, and overdue flag."""
    r = governance['rightsizing']
    window, due = r['unused_after_days'], r['finding_due_days']
    infrequent = [(x['identity'], x['grant']) for x in r.get('infrequent', [])]
    findings = []
    for name, (owner, keys) in sorted(grants(inventory, governance).items()):
        u = usage.get(name, {})
        registered = u.get('registered')
        for key in keys:
            if any(i == name and fnmatch.fnmatchcase(key, g) for i, g in infrequent):
                continue
            last = u.get('last_used', {}).get(key) or registered
            if last is None:
                # No usage record and no registration date: the export missed the entity.
                findings.append({'entity': name, 'grant': key, 'owner': owner, 'idle_days': None, 'overdue': True,
                                 'reason': 'no usage record for this entity'})
                continue
            idle = (as_of - dt.date.fromisoformat(last)).days
            if idle > window:
                findings.append({'entity': name, 'grant': key, 'owner': owner, 'idle_days': idle,
                                 'overdue': idle > window + due, 'reason': f'unused for {idle} days'})
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('usage')
    ap.add_argument('--as-of', required=True)
    ap.add_argument('--report')
    ap.add_argument('--inventory', default=os.path.join(HERE, 'workloads.yaml'))
    ap.add_argument('--governance', default=os.path.join(HERE, 'npe-governance.yaml'))
    a = ap.parse_args(argv)
    inv = yaml.safe_load(open(a.inventory, encoding='utf-8'))
    gov = yaml.safe_load(open(a.governance, encoding='utf-8'))
    usage = json.load(open(a.usage, encoding='utf-8'))
    found = decide(inv, gov, usage, dt.date.fromisoformat(a.as_of))
    if a.report:
        json.dump({'as_of': a.as_of, 'findings': found}, open(a.report, 'w', encoding='utf-8'), indent=2)
    for f in found:
        print(f"{f['entity']}: {f['grant']} {f['reason']}, for {f['owner']}" + (' (overdue)' if f['overdue'] else ''))
    overdue = [f for f in found if f['overdue']]
    print(f'{len(found)} grants proposed for removal, {len(overdue)} overdue')
    return 1 if overdue else 0


if __name__ == '__main__':
    sys.exit(main())
