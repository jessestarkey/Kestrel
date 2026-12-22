"""Check KESTREL's network isolation. RS-3.2.1, under IRP Section 5.

The rules:
  (1) Actions. Each enforcement point names a containment action and its reversal, each
      in the playbook catalog with a guard, and a release playbook runs every reversal.
  (2) Hub firewalls. The quarantine group is a dynamic group in the rule base. Every rule
      that names it comes before every other allow rule, the allow rules that name it
      reach only the destinations keeps_open lists, and a deny covers each direction.
  (3) Fabric. The quarantine groups consume only the contracts keeps_open names, every
      excluded segment is a data center segment, Tier 0, the IT/OT DMZ, and the
      management network are excluded, and the ACI root builds the groups from this file.
  (4) Indicators. An incident block lands in the indicator feed's block tier, expires
      within 90 days, and names its incident as its source.
  (5) Not automated. Each enforcement point left out says why and what is done instead.
  (6) Each RS-3.2.1 playbook that contains collects evidence first.
  (7) IRP Section 5 describes network isolation, tracing to RS-3.2.1.

Run from the repository root: python infra/response/check_isolation.py [isolation.yaml]
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MUST_EXCLUDE = {'dc-tier0', 'it-ot-dmz', 'dc-oob-management'}


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def check(iso, playbooks, rb, flows, segments, feed, aci_tf, irp, collect_actions):
    errors = []
    ep = iso.get('enforcement_points') or {}
    cat = playbooks.get('actions') or {}
    pbs = [p for p in playbooks.get('playbooks') or [] if p.get('owner') == 'RS-3.2.1']
    # (1) Actions.
    releases = set()
    for k, e in ep.items():
        for a in (e.get('contain'), e.get('release')):
            if k == 'indicator-feed' and a == e.get('release'):
                continue
            if a not in cat or not os.path.exists(os.path.join(ROOT, str(cat[a].get('guard')))):
                errors.append(f'{k}: action {a} must be in the playbook catalog with a guard that exists')
        if k != 'indicator-feed':
            if not e.get('release'):
                errors.append(f'{k}: every containment needs its reversal')
            releases.add(e.get('release'))
    if not any(releases <= set(p.get('steps') or []) for p in pbs):
        errors.append(f'a release playbook must run every reversal: {sorted(r for r in releases if r)}')
    # (2) Hub firewalls.
    group = (ep.get('hub-firewalls') or {}).get('group')
    dg = (rb.get('dynamic_groups') or {}).get(group) or {}
    if f"'{group}'" not in str(dg.get('filter')):
        errors.append(f'hub-firewalls: {group} must be a dynamic group in the rule base, filtered on its own tag')
    keep = {k.get('firewall_rule') for k in iso.get('keeps_open') or [] if k.get('firewall_rule')}
    rules = rb.get('rules') or []
    names = [r['name'] for r in rules]
    mine = [i for i, r in enumerate(rules) if group in r['source'] + r['destination']]
    others = [i for i, r in enumerate(rules) if r['action'] == 'allow' and i not in mine]
    if not mine or (others and max(mine) > min(others)):
        errors.append(f'hub-firewalls: every rule naming {group} must come before every other allow rule')
    for k in sorted(keep - set(names)):
        errors.append(f'keeps_open: firewall rule {k} does not exist')
    for i in mine:
        r = rules[i]
        if r['action'] == 'allow' and (r['name'] not in keep or r['source'] != [group]):
            errors.append(f"{r['name']}: an allow from the quarantine group must be one keeps_open lists")
    deny_from = any(r['action'] == 'deny' and r['source'] == [group] and r['destination'] == ['any'] for r in (rules[i] for i in mine))
    deny_to = any(r['action'] == 'deny' and r['destination'] == [group] and r['source'] == ['any'] for r in (rules[i] for i in mine))
    if not (deny_from and deny_to):
        errors.append(f'hub-firewalls: {group} needs a deny in each direction')
    # (3) Fabric.
    fab = ep.get('fabric') or {}
    contracts = {c['name'] for c in flows['datacenter']['contracts']}
    kept = {k.get('fabric_contract') for k in iso.get('keeps_open') or [] if k.get('fabric_contract')}
    for c in fab.get('consumes') or []:
        if c not in contracts or c not in kept:
            errors.append(f'fabric: the quarantine groups consume {c}, which keeps_open must name and flows.yaml must hold')
    for k in sorted(kept - contracts):
        errors.append(f'keeps_open: fabric contract {k} is not in flows.yaml')
    dc = {s['id'] for s in segments if s['site'] == 'data_center'}
    ex = {e.get('segment') for e in fab.get('excluded') or []}
    for s in sorted(ex - dc):
        errors.append(f'fabric: excluded segment {s} is not a data center segment')
    for s in sorted(MUST_EXCLUDE - ex):
        errors.append(f'fabric: {s} must have no quarantine group')
    for e in fab.get('excluded') or []:
        if not e.get('reason') or not e.get('instead'):
            errors.append(f"fabric: excluded segment {e.get('segment')} needs its reason and what is done instead")
    if 'response/isolation.yaml' not in aci_tf or 'resource "aci_application_epg" "quarantine"' not in aci_tf:
        errors.append('fabric: the ACI root must build the quarantine groups from isolation.yaml')
    # (4) Indicators.
    ib = iso.get('indicator_block') or {}
    if ib.get('confidence', 0) < feed['tiers']['block']['min_confidence']:
        errors.append('indicator_block: an incident block must land in the feed\'s block tier')
    if not 0 < ib.get('hold_days', 0) <= 90:
        errors.append('indicator_block: an incident block expires within 90 days unless renewed')
    if ib.get('source_prefix') != 'incident:':
        errors.append('indicator_block: each indicator names its incident as its source')
    # (5) Not automated.
    for n in iso.get('not_automated') or []:
        if not n.get('reason') or not n.get('instead'):
            errors.append(f"not_automated: {n.get('point')} needs its reason and what is done instead")
    # (6) Collection first.
    contain = {e.get('contain') for k, e in ep.items() if k != 'indicator-feed'}
    for p in pbs:
        seen = False
        for s in p.get('steps') or []:
            seen = seen or s in collect_actions
            if s in contain and not seen:
                errors.append(f"{p['id']}: contains with {s} before collecting evidence")
    # (7) The IRP.
    sec5 = re.search(r'^## 5\. .*?(?=^## |\Z)', irp, re.S | re.M)
    para = re.search(r'\*\*Network isolation\.\*\* \*Traces to RS-3\.2\.1\.\*[^\n]*', sec5.group(0) if sec5 else '')
    if not para:
        errors.append('IRP Section 5 must describe network isolation, tracing to RS-3.2.1')
    return errors


if __name__ == '__main__':
    iso = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'isolation.yaml'), encoding='utf-8'))
    errors = check(iso, y('infra', 'splunk', 'playbooks.yaml'), y('infra', 'network', 'rulebase.yaml'),
                   y('infra', 'network', 'flows.yaml'), y('infra', 'network', 'segments.yaml')['segments'],
                   y('infra', 'detection', 'ioc-feed.yaml'),
                   open(os.path.join(ROOT, 'infra', 'network', 'aci', 'main.tf'), encoding='utf-8').read(),
                   open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Incident-Response-Plan.md'), encoding='utf-8').read(),
                   set(y('infra', 'response', 'collection.yaml')['collect_actions']))
    if errors:
        print('\n'.join(errors))
        sys.exit(1)
    ex = len(iso['enforcement_points']['fabric']['excluded'])
    print(f"Network isolation: {len(iso['enforcement_points'])} enforcement points each with its reversal, the quarantine "
          f"denied before every allow rule, {ex} data center segments excluded with reasons, and every containment collecting first")
