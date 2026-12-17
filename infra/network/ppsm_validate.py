"""Compare the rules deployed on the hubs with the approved PPS baseline. NE-2.12.3.

The nightly network drift job plans the Panorama root against the live devices. The
plan's prior state holds the shared rule base as Panorama returned it, so this reads what
is deployed, not what the repository says. Every deployed allow rule that crosses a
boundary must carry only services an entry registers at that boundary under that rule's
name. A deployed crossing with no entry fails the job, which Splunk raises as a finding.
An entry whose rule is not deployed is reported, since a registration may precede its
rule, and does not fail the job.

Run: python infra/network/ppsm_validate.py <plan.json> [--report out.json]
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppsm_lib import crossings, ports


def deployed(plan):
    """The deployed security rules and service objects from a plan's prior state."""
    resources = (plan.get('prior_state') or {}).get('values', {}).get('root_module', {}).get('resources', [])
    rules, services = [], {}
    for r in resources:
        v = r.get('values') or {}
        if r.get('type') == 'panos_security_policy':
            rules += v.get('rules') or []
        elif r.get('type') == 'panos_service':
            for proto, spec in (v.get('protocol') or {}).items():
                if spec:
                    services[v['name']] = {'protocol': proto, 'port': str(spec['destination_port']).split('-')[0]}
    return rules, services


def validate(plan, baseline, rulebase):
    cloud = set(rulebase['zones']['spokes'])
    rules, services = deployed(plan)
    registered = {(e['boundary'], e['direction'], e['protocol'], int(e['port'])): set(e.get('rules') or [])
                  for e in baseline['entries']}
    report = {'rules_read': len(rules), 'unregistered': [], 'not_deployed': [], 'unknown_application': []}
    names = set()
    for r in rules:
        rule = {'name': r['name'], 'action': r.get('action'), 'from': r.get('source_zones') or [],
                'to': r.get('destination_zones') or [], 'applications': r.get('applications') or [],
                'services': r.get('services') or []}
        names.add(rule['name'])
        for b, d in sorted(crossings(rule, cloud)):
            for proto, port in sorted(ports(rule, services, lambda a: report['unknown_application'].append({'rule': rule['name'], 'application': a}))):
                if rule['name'] not in registered.get((b, d, proto, port), set()):
                    report['unregistered'].append({'rule': rule['name'], 'boundary': b, 'direction': d, 'protocol': proto, 'port': port})
    for e in baseline['entries']:
        for n in e.get('rules') or []:
            if n not in names:
                report['not_deployed'].append({'entry': e['id'], 'rule': n})
    return report


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    plan = json.load(open(args[0], encoding='utf-8'))
    baseline = yaml.safe_load(open(os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8'))
    rulebase = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
    report = validate(plan, baseline, rulebase)
    if '--report' in sys.argv:
        json.dump(report, open(sys.argv[sys.argv.index('--report') + 1], 'w', encoding='utf-8'), indent=1)
    for x in report['unregistered']:
        print(f"UNREGISTERED: {x['rule']} allows {x['protocol']}/{x['port']} {x['direction']} at {x['boundary']}")
    for x in report['unknown_application']:
        print(f"UNKNOWN: {x['rule']} carries {x['application']} across a boundary with no known port")
    for x in report['not_deployed']:
        print(f"not deployed: {x['entry']} names {x['rule']}")
    if report['unregistered'] or report['unknown_application']:
        sys.exit(1)
    print(f"{report['rules_read']} deployed rules read, every boundary crossing registered")
