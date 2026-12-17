"""Summarize the asset inventory's state for the inventory dashboard. DI-1.1.4.

The hourly sync reconciles discovery with the inventory (reconcile.py). This turns the
same three exports into the dashboard's figures, computing nothing reconcile.py does not
already decide:
  coverage    the share of discovered assets the inventory already records
  tagged      the share of discovered assets carrying every required tag
  drift       assets discovered but not recorded, recorded with a stale attribute, and
              recorded but no longer discovered, each awaiting the next sync
  unmanaged   discovered assets missing a required tag, with the tags missing and the
              owning team, if the asset names one
  unsanctioned subscriptions outside the KESTREL management group
It also breaks coverage down by owning team, so each team sees its own gaps.

Run: python infra/inventory/dashboard.py <discovered.json> <inventory.json> <subscriptions.json> [out.json]
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reconcile import reconcile  # noqa: E402


def pct(n, d):
    return round(100 * n / d, 1) if d else 100.0


def summarize(discovered, inventory, subscriptions):
    r = reconcile(discovered, inventory, subscriptions)
    found = {a['id']: a for a in discovered}
    unmanaged = {u['id']: u['missing'] for u in r['unmanaged']}
    recorded = [i for i in found if i not in r['new']]
    teams = {}
    for i, a in found.items():
        t = teams.setdefault(a.get('owner_team') or 'No owning team', {'discovered': 0, 'recorded': 0, 'unmanaged': 0})
        t['discovered'] += 1
        t['recorded'] += i not in r['new']
        t['unmanaged'] += i in unmanaged
    return {
        'discovered': len(found),
        'recorded': len(recorded),
        'coverage_percent': pct(len(recorded), len(found)),
        'tagged_percent': pct(len(found) - len(unmanaged), len(found)),
        'drift': {'new': len(r['new']), 'changed': len(r['changed']), 'retired': len(r['retired'])},
        'drift_items': {k: [{'id': x, 'name': x.rsplit('/', 1)[-1]} for x in r[k]] for k in ('new', 'changed', 'retired')},
        'unmanaged': [{'id': i, 'name': found[i].get('name', i.rsplit('/', 1)[-1]), 'owner_team': found[i].get('owner_team') or 'No owning team',
                       'missing': m} for i, m in sorted(unmanaged.items())],
        'unsanctioned': [{'id': s['subscriptionId'], 'name': s.get('name', '')} for s in subscriptions if s['subscriptionId'] in r['unsanctioned']],
        'teams': [{'team': k, **v, 'coverage_percent': pct(v['recorded'], v['discovered'])} for k, v in sorted(teams.items())],
    }


if __name__ == '__main__':
    loads = [json.load(open(p, encoding='utf-8')) for p in sys.argv[1:4]]
    s = summarize(*loads)
    if len(sys.argv) > 4:
        json.dump(s, open(sys.argv[4], 'w', encoding='utf-8'), indent=1)
    print(f"{s['discovered']} discovered, {s['coverage_percent']}% recorded, {s['tagged_percent']}% fully tagged, "
          f"{sum(s['drift'].values())} drifted, {len(s['unmanaged'])} unmanaged, {len(s['unsanctioned'])} unsanctioned subscriptions")
