"""Bind every resource to its backup policy, and check the binding rules. RC-1.5.1 and RC-1.5.2.

Run with no arguments, it checks the rules and the backup standard:
  (1) There is one policy per recovery objective. Each states what it guarantees and what
      every backup on it captures, and the Contingency Plan's Section 4 states the same.
  (2) Every rule names a mechanism, and every enforced mechanism's code holds what it
      claims. A planned mechanism has a due date the demo clock has not passed.
  (3) Every resource type the OpenTofu creates is bound by a cloud rule, rebuilt from
      code, or held as logs.
  (4) Every data center and alternate site host matches a rule, and every rule's group and
      system exist. A system whose entry is in place has a Veeam job on that group, an
      export, or a setting the baseline verifies.

With `report EXPORT.json`, it binds each resource in an asset inventory export, shaped
like Jira Service Management Assets' export, and each inventory host, and prints one line
per resource. It exits non-zero when any resource has no valid recovery-objective tag or
matches no rule, so the gap is reported rather than left silently unbound.

Run from the repository root: python infra/backup/binding.py [report EXPORT.json]
"""
import datetime, fnmatch, glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
INFRA = os.path.join(ROOT, 'infra')


def load(name, env=None):
    path = os.environ.get(env) if env and os.environ.get(env) else os.path.join(HERE, name)
    return yaml.safe_load(open(path, encoding='utf-8'))


rules = load('binding.yaml', 'BINDING_RULES')
policies = load('policies.yaml', 'BACKUP_POLICIES')['policies']
coverage = load('coverage.yaml')
jobs = load('jobs.yaml', 'BACKUP_JOBS')['jobs']
exports = load('exports.yaml')['exports']
fw = yaml.safe_load(open(os.path.join(INFRA, 'inventory', 'tagging.yaml'), encoding='utf-8'))
OBJECTIVES = [str(o) for o in fw['tags']['recovery-objective']['allowed']]
inventory = yaml.safe_load(open(os.environ.get('BINDING_INVENTORY') or os.path.join(INFRA, 'ansible', 'inventories', 'datacenter', 'hosts.yml'), encoding='utf-8'))
cp = open(os.environ.get('BACKUP_CP') or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contingency-Plan.md'), encoding='utf-8').read()
clock = datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
systems = {s['name']: s for s in coverage['systems']}
mechs = rules.get('mechanisms') or {}

# Each inventory group's hosts, children included.
groups = {}


def walk(node):
    found = set()
    for k, v in (node or {}).items():
        hosts = set(((v or {}).get('hosts') or {}))
        hosts |= walk((v or {}).get('children'))
        groups[k] = groups.get(k, set()) | hosts
        found |= hosts
    return found


walk(inventory)


def bind_cloud(r):
    """The rule that binds one exported resource, or None."""
    for rule in rules.get('cloud') or []:
        if not fnmatch.fnmatch(r.get('type', '').lower(), rule['type']):
            continue
        if rule.get('name') and not re.search(rule['name'], r.get('name', '')):
            continue
        if rule.get('segment') and r.get('segment') != rule['segment']:
            continue
        return rule
    return None


def bind_host(host):
    """The first datacenter rule whose group holds the host, or None."""
    return next((d for d in rules.get('datacenter') or [] if host in groups.get(d['group'], set())), None)


def protected_groups():
    """Inventory groups a Veeam job targets."""
    return {j.get('group') for j in jobs if j.get('platform') == 'veeam' and j.get('kind') != 'file'}


def check():
    errors = []
    # (1) The standard.
    if sorted(policies) != sorted(OBJECTIVES):
        errors.append(f'(1) the policies are {sorted(policies)}, but the objectives are {sorted(OBJECTIVES)}')
    sec4 = re.search(r'^## 4\. Backup Policy.*?(?=^## )', cp, re.M | re.S)
    rows = dict(re.findall(r'^\| Policy `([0-9a-z]+)` \| (.+?) \| (?:.+?) \|$', sec4.group(0), re.M)) if sec4 else {}
    for obj, p in policies.items():
        if not str(p.get('guarantees', '')).strip() or not p.get('captures'):
            errors.append(f'(1) {obj}: states no guarantee or no capture scope')
        elif rows.get(obj) != p['guarantees']:
            errors.append(f"(1) {obj}: the Contingency Plan's Section 4 does not state its guarantee")
    # (2) Mechanisms.
    for name, m in mechs.items():
        if m.get('status') == 'enforced' and m.get('enforced_in'):
            e = m['enforced_in']
            path = os.path.join(ROOT, e['file'])
            text = open(path, encoding='utf-8').read() if os.path.isfile(path) else ''
            for h in e.get('has') or []:
                if h not in text:
                    errors.append(f'(2) {name}: {e["file"]} does not hold {h!r}')
        elif m.get('status') == 'planned':
            if not m.get('due') or datetime.date.fromisoformat(str(m['due'])) < clock:
                errors.append(f'(2) {name}: a planned mechanism needs a due date the clock has not passed')
        elif m.get('status') != 'enforced':
            errors.append(f'(2) {name}: status must be enforced or planned')
    for rule in (rules.get('cloud') or []):
        if rule.get('mechanism') not in mechs:
            errors.append(f'(2) the cloud rule for {rule["type"]} names no defined mechanism')
    # (3) Every OpenTofu resource type is bound.
    created = set()
    for f in glob.glob(os.path.join(INFRA, '**', '*.tf'), recursive=True):
        if '.terraform' not in f:
            created |= set(re.findall(r'^resource "(azurerm_[a-z0-9_]+)"', open(f, encoding='utf-8').read(), re.M))
    bound = {t for rule in rules.get('cloud') or [] for t in rule.get('azurerm') or []}
    bound |= set(coverage.get('rebuilt_from_code') or []) | set(coverage.get('logs') or [])
    for t in sorted(created - bound):
        errors.append(f'(3) {t}: the OpenTofu creates it, but no binding rule covers it')
    # (4) Hosts.
    vjobs, exported = protected_groups(), {e['system'] for e in exports if e['status'] == 'in-place'}
    for d in rules.get('datacenter') or []:
        if d['group'] not in groups:
            errors.append(f'(4) the rule for {d["group"]} names a group the inventory lacks')
        if d.get('system'):
            s = systems.get(d['system'])
            if not s:
                errors.append(f'(4) {d["group"]}: binds to {d["system"]!r}, which is not in the coverage baseline')
            elif s['status'] == 'in-place' and d['group'] not in vjobs and d['system'] not in exported and not s.get('verify'):
                errors.append(f'(4) {d["group"]}: {d["system"]} claims in-place, but no job, export, or setting protects it')
        elif not str(d.get('rebuilt', '')).strip():
            errors.append(f'(4) {d["group"]}: names neither a system nor why it is rebuilt')
    every = set().union(*groups.values()) if groups else set()
    for h in sorted(every):
        if not bind_host(h):
            errors.append(f'(4) {h}: matches no binding rule')
    return errors, len(every)


def report(export):
    lines, exceptions = [], []
    for r in export:
        obj = r.get('recovery-objective', '')
        rule = bind_cloud(r)
        if obj not in policies:
            exceptions.append(f"{r.get('name')}: recovery-objective tag {obj!r} names no policy")
        elif not rule:
            exceptions.append(f"{r.get('name')}: {r.get('type')} matches no binding rule")
        else:
            m = mechs[rule['mechanism']]
            lines.append(f"{r['name']}: {obj} policy by {rule['mechanism']}{' (planned, due ' + str(m['due']) + ')' if m['status'] == 'planned' else ''}")
    vjobs = protected_groups()
    for h in sorted(set().union(*groups.values())):
        d = bind_host(h)
        if not d:
            exceptions.append(f'{h}: matches no binding rule')
        elif d.get('rebuilt'):
            lines.append(f'{h}: rebuilt, {d["rebuilt"]}')
        else:
            s = systems[d['system']]
            if d['group'] in vjobs:
                how = 'veeam-agent'
            elif any(e['system'] == d['system'] and e['status'] == 'in-place' for e in exports):
                how = 'service-export'
            elif s['status'] == 'in-place' and s.get('verify'):
                how = 'the setting the baseline verifies'
            else:
                how = 'nothing yet, a coverage gap'
            lines.append(f'{h}: {s["recovery_objective"]} policy by {how}, as {d["system"]}')
    return lines, exceptions


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'report':
        lines, exceptions = report(json.load(open(sys.argv[2], encoding='utf-8')))
        print('\n'.join(lines))
        if exceptions:
            print('\nExceptions, each opened against its owner:\n' + '\n'.join(exceptions))
            sys.exit(1)
        sys.exit(0)
    errors, hosts = check()
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    print(f"{len(policies)} policies, each stating its guarantee, {len(rules.get('cloud') or [])} cloud rules over "
          f"{len(mechs)} mechanisms, and {len(rules.get('datacenter') or [])} host rules binding all {hosts} inventory hosts")
