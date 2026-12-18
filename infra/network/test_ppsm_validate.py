"""Prove ppsm_validate.py catches a deployed crossing the PPS baseline does not register.

Each case builds a plan's prior state from the committed rule base, as Panorama would
return it after a clean apply, then changes what is deployed. Run from the repository
root: python infra/network/test_ppsm_validate.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ppsm_validate import validate

rb = yaml.safe_load(open(os.path.join(HERE, 'rulebase.yaml'), encoding='utf-8'))
baseline = yaml.safe_load(open(os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8'))


def plan_of(rules):
    """A plan whose prior state holds these rules and the rule base's service objects."""
    resources = [{'type': 'panos_security_policy', 'values': {'rules': [
        {'name': r['name'], 'action': r['action'], 'source_zones': r['from'], 'destination_zones': r['to'],
         'applications': r['applications'], 'services': r.get('services', ['application-default'])} for r in rules]}}]
    for name, s in rb['services'].items():
        resources.append({'type': 'panos_service', 'values': {'name': name, 'protocol': {s['protocol']: {'destination_port': s['port']}}}})
    return {'prior_state': {'values': {'root_module': {'resources': resources}}}}


def with_rule(**changes):
    rules = copy.deepcopy(rb['rules'])
    rules.insert(0, {'name': 'added-on-the-device', 'action': 'allow', 'from': ['plat-prod'], 'to': ['outside'], 'applications': ['ssl'], **changes})
    return plan_of(rules)


failed = []
clean = validate(plan_of(rb['rules']), baseline, rb)
if clean['unregistered'] or clean['unknown_application'] or clean['not_deployed']:
    failed.append(f'the rule base as written was not clean: {clean}')

CASES = {
    'an outbound rule added on the device': with_rule(),
    'an inbound rule opening SSH to the DMZ': with_rule(**{'from': ['outside'], 'to': ['dmz'], 'applications': ['ssh']}),
    'a data center rule on an unregistered service port': with_rule(**{'from': ['datacenter'], 'services': ['kestrel-splunk-hec']}),
}
for name, plan in CASES.items():
    r = validate(plan, baseline, rb)
    caught = bool(r['unregistered'] or r['unknown_application'])
    if not caught:
        failed.append(name)
    print(f"{'caught' if caught else 'MISSED'}: {name}")

# A rule removed from the device leaves its entry reported, without failing the job.
gone = validate(plan_of([r for r in rb['rules'] if r['name'] != 'f29-time']), baseline, rb)
if {'entry': 'PPS-07', 'rule': 'f29-time'} not in gone['not_deployed'] or gone['unregistered']:
    failed.append('a removed rule was not reported as not deployed')

if failed:
    sys.exit('\n'.join(failed))
print(f'{len(CASES)} unregistered crossings caught, a removed rule reported, and the rule base as written passes')
