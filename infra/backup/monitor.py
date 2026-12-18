"""Monitor backup policy compliance and coverage. RC-1.7.1 and RC-1.7.2.

The weekly job runs two comparisons and opens a service desk ticket for each finding:

  retention PROTECTION.json
      RC-1.7.1. Measures each protected resource's applied settings against the policy
      its recovery objective requires: the policy applied, the schedule, the copies kept
      for each unit, and the immutable period. Every divergence is reported under the
      objective it failed, with who changed the setting and when, so the exception
      process can act on a local override. Retention shorter than the records floor the
      DMP sets for the resource's data is also a records finding.

  coverage ASSETS.json PROTECTION.json
      RC-1.7.2. Reconciles the asset inventory with what is protected. Every resource
      binding.py binds to a backup mechanism, rather than to rebuilding or logs, must
      appear in the protection report, and every data center host bound to a system must
      have a Veeam job or an export. A resource with no owning team is escalated to
      Asset Inventory and Discovery instead of being ticketed as a backup gap.

Run with no arguments, it checks the coverage gap register, coverage-gaps.yaml:
  (1) Every system with bound data center hosts but no job or export has exactly one
      entry, and no entry names a system that is not a gap or a retention divergence.
  (2) Every entry has an owner, a ticket, and one of three dispositions. bind needs a due
      date the demo clock has not passed, exception needs the approval and the risk
      acceptance that cover it, and retire needs the change that retires the resource.

Run from the repository root: python infra/backup/monitor.py [retention|coverage ...]
"""
import datetime, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import binding  # noqa: E402

DAYS = {'daily': 1, 'weekly': 7, 'monthly': 31}
clock = binding.clock
policies = binding.policies


def longest(retention):
    return max([n * DAYS[u] for u, n in (retention or {}).items()] or [0])


def retention(protection):
    """Divergences by objective, each naming the setting, its author, and its date."""
    found = {}
    for p in protection:
        obj = p.get('objective')
        pol = policies.get(obj)
        if not pol:
            found.setdefault('untiered', []).append(f"{p['resource']}: objective {obj!r} names no policy")
            continue
        why = []
        if p.get('applied_policy') != obj:
            why.append(f"runs the {p.get('applied_policy')} policy")
        if p.get('schedule_minutes', 10**9) > pol['schedule_minutes']:
            why.append(f"runs every {p.get('schedule_minutes')} minutes against {pol['schedule_minutes']}")
        held, need = p.get('retention') or {}, pol['retention']
        if longest(held) < longest(need):
            why.append(f'keeps copies {longest(held)} days against {longest(need)}')
        elif need.get('daily') and held.get('daily', 0) and held['daily'] < need['daily']:
            why.append(f"keeps {held['daily']} daily copies against {need['daily']}")
        if p.get('immutable_days', 0) < pol['immutable_days']:
            why.append(f"locks copies {p.get('immutable_days')} days against {pol['immutable_days']}")
        if p.get('records_floor_days') and longest(held) < p['records_floor_days']:
            why.append(f"is under the DMP's {p['records_floor_days']}-day records floor, a records finding too")
        if why:
            found.setdefault(obj, []).append(f"{p['resource']}: {', '.join(why)}, set by {p.get('changed_by')} on {p.get('changed')}")
    return found


def coverage(assets, protection):
    """Gaps, unmanaged resources, and bound hosts with nothing protecting them."""
    names = {p['resource'] for p in protection}
    gaps, unmanaged = [], []
    for r in assets:
        rule = binding.bind_cloud(r)
        if not rule or rule['mechanism'] in ('rebuilt-from-code', 'logs'):
            continue
        if not r.get('owner-team'):
            unmanaged.append(f"{r['name']}: no owning team, escalated to Asset Inventory and Discovery")
        elif r['name'] not in names:
            gaps.append(f"{r['name']}: bound to {rule['mechanism']} but not protected")
    return gaps, unmanaged + [f'{s}: {n} bound hosts, no job or export' for s, n in host_gaps().items()]


def host_gaps():
    """Systems with bound inventory hosts that no Veeam job or export protects."""
    vjobs = binding.protected_groups()
    exported = {e['system'] for e in binding.exports if e['status'] == 'in-place'}
    out = {}
    for h in sorted(set().union(*binding.groups.values())):
        d = binding.bind_host(h)
        if d and d.get('system') and d['group'] not in vjobs and d['system'] not in exported and not binding.systems[d['system']].get('verify'):
            out[d['system']] = out.get(d['system'], 0) + 1
    return out


def check(reg):
    errors = []
    entries = reg.get('gaps') or []
    gap_systems = host_gaps()
    named = [g.get('system') for g in entries if g.get('kind') == 'coverage']
    for s in gap_systems:
        if named.count(s) != 1:
            errors.append(f'(1) {s}: has bound hosts with no job or export, and {named.count(s)} register entries, not one')
    for g in entries:
        gid = g.get('id', '?')
        if g.get('kind') == 'coverage' and g.get('system') not in gap_systems:
            errors.append(f'(1) {gid}: {g.get("system")} is no longer a coverage gap, so the entry is stale')
        if g.get('kind') not in ('coverage', 'retention'):
            errors.append(f'(1) {gid}: kind must be coverage or retention')
        if g.get('system') not in binding.systems:
            errors.append(f'(1) {gid}: {g.get("system")!r} is not in the coverage baseline')
        if not g.get('owner') or not g.get('ticket'):
            errors.append(f'(2) {gid}: needs an owner and a ticket')
        d = g.get('disposition')
        if d == 'bind':
            if not g.get('due') or datetime.date.fromisoformat(str(g['due'])) < clock:
                errors.append(f'(2) {gid}: a bind disposition needs a due date the clock has not passed')
        elif d == 'exception':
            if not g.get('approved_by') or not g.get('acceptance'):
                errors.append(f'(2) {gid}: an exception names its approval and its risk acceptance')
        elif d == 'retire':
            if not g.get('change'):
                errors.append(f'(2) {gid}: a retirement names its change request')
        else:
            errors.append(f'(2) {gid}: disposition must be bind, exception, or retire')
    return errors


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['retention']:
        found = retention(json.load(open(args[1], encoding='utf-8')))
        for obj in [o for o in list(policies) + ['untiered'] if o in found]:
            print(f'{obj} policy:\n  ' + '\n  '.join(found[obj]))
        sys.exit(1 if found else 0)
    if args[:1] == ['coverage']:
        gaps, escalated = coverage(json.load(open(args[1], encoding='utf-8')), json.load(open(args[2], encoding='utf-8')))
        print('\n'.join(gaps + escalated))
        sys.exit(1 if gaps or escalated else 0)
    reg = yaml.safe_load(open(os.environ.get('BACKUP_GAPS') or os.path.join(HERE, 'coverage-gaps.yaml'), encoding='utf-8'))
    errors = check(reg)
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"{len(reg.get('gaps') or [])} gaps in the register, each with an owner and a disposition, "
          f"covering all {len(host_gaps())} systems whose bound hosts have no job or export")
