"""Reconcile what discovery finds with what the asset inventory holds. DI-1.1.1 to DI-1.1.3.

Given the discovery exports and the inventory export, it sorts every asset into one of:
  new         discovered but not yet in the inventory, so the sync adds it
  changed     in both, with an attribute that differs, so the sync updates it
  retired     in the inventory but no longer discovered, so it is marked retired
  unmanaged   discovered without every required tag, so its owner is ticketed
and lists every subscription outside the KESTREL management group as unsanctioned.

Run: python infra/inventory/reconcile.py <discovered.json> <inventory.json> <subscriptions.json>
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = yaml.safe_load(open(os.path.join(HERE, 'assets-schema.yaml'), encoding='utf-8'))['required_attributes']
ATTRS = ['name', 'type', 'location', 'subscription'] + REQUIRED


def tags_of(row):
    return {t: row.get(t.replace('-', '_'), '') for t in REQUIRED}


def reconcile(discovered, inventory, subscriptions):
    found = {r['id']: {**{k: r.get(k, '') for k in ('name', 'type', 'location', 'subscription')}, **tags_of(r)} for r in discovered}
    held = {r['id']: r for r in inventory if r.get('status') != 'retired'}
    report = {'new': [], 'changed': [], 'retired': [], 'unmanaged': [], 'unsanctioned': []}
    for rid, rec in found.items():
        if rid not in held:
            report['new'].append(rid)
        elif any(rec[a] != held[rid].get(a, '') for a in ATTRS):
            report['changed'].append(rid)
        missing = [t for t in REQUIRED if not rec[t]]
        if missing:
            report['unmanaged'].append({'id': rid, 'missing': missing})
    report['retired'] = sorted(set(held) - set(found))
    report['unsanctioned'] = [s['subscriptionId'] for s in subscriptions
                              if 'kestrel' not in json.dumps(s.get('chain', [])).lower()]
    return report


if __name__ == '__main__':
    loads = [json.load(open(p, encoding='utf-8')) for p in sys.argv[1:4]]
    print(json.dumps(reconcile(*loads), indent=1))
