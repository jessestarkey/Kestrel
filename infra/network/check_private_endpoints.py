"""Check how KESTREL watches its private endpoints. NE-2.1.3.

The rules, from the SADD's NE-2.1 design and CMP Section 10:
  (1) Every service service-integration.yaml reaches through a private endpoint has one
      entry, and every entry names such a service.
  (2) Each entry is resolved by the endpoint posture job, under a name in one of the
      private DNS zones the private-dns root builds, or is delegated to the vault network
      job. Its spoke has a private endpoint subnet.
  (3) Each entry names the IL5 initiative's policy that keeps public access off, or says
      why none applies.
  (4) The job's playbook runs the posture script on the named host group, its result file
      is forwarded to Splunk with its sourcetype parsed, and the detections cover a failed
      result, a stale job, a denied public access attempt, a deleted endpoint, and denied
      flows to an endpoint subnet. Exemptions are raised by the vault protection detection.

Run from the repository root: python infra/network/check_private_endpoints.py [private-endpoints.yaml]
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from endpoint_posture import subnet

reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'private-endpoints.yaml'), encoding='utf-8'))
services = {s['id']: s for s in yaml.safe_load(open(os.path.join(HERE, 'service-integration.yaml'), encoding='utf-8'))['services']}
zones = set(re.findall(r'"(privatelink[^"]*|[a-z]+\.privatelink[^"]*)"', open(os.path.join(INFRA, 'landing-zone', 'private-dns', 'kestrel.auto.tfvars'), encoding='utf-8').read()))
initiative = {d['policyDefinitionName'] for d in json.load(open(os.path.join(INFRA, 'policy', 'azure', 'initiatives', 'kestrel-il5-secure-configuration.json'), encoding='utf-8'))['properties']['policyDefinitions']}
sources = yaml.safe_load(open(os.path.join(INFRA, 'splunk', 'sources.yaml'), encoding='utf-8'))['sources']
props = open(os.path.join(INFRA, 'splunk', 'apps', 'kestrel_parsing', 'default', 'props.conf'), encoding='utf-8').read()
detections = open(os.path.join(INFRA, 'splunk', 'detections', 'endpoint-posture.yaml'), encoding='utf-8').read()
errors = []

# (1) Coverage.
pe = {k for k, s in services.items() if s['mode'] == 'private-endpoint'}
listed = [e['service'] for e in reg['endpoints']]
for s in sorted(pe - set(listed)):
    errors.append(f'{s}: a private endpoint service with no monitoring entry')
for s in sorted(set(listed) - pe):
    errors.append(f'{s}: not a private endpoint service in service-integration.yaml')
if len(listed) != len(set(listed)):
    errors.append('a service is listed twice')

# (2) and (3) Each entry.
for e in reg['endpoints']:
    s = e['service']
    if s not in services:
        continue
    if e.get('delegated_to'):
        if e['delegated_to'] != 'vault-network' or not any(x['id'] == 'vault-network' for x in sources):
            errors.append(f'{s}: delegated to a job that does not exist')
    else:
        zone = e.get('zone', '')
        suffix = zone.replace('privatelink.', '', 1)
        if zone not in zones:
            errors.append(f'{s}: zone {zone} is not one the private-dns root builds')
        elif not e.get('fqdn', '').endswith('.' + suffix):
            errors.append(f"{s}: {e.get('fqdn')} is not a name that resolves through {zone}")
        try:
            subnet(services[s]['spoke'])
        except (OSError, AttributeError):
            errors.append(f"{s}: spoke {services[s]['spoke']} has no private endpoint subnet")
    if e.get('policy'):
        if e['policy'] not in initiative:
            errors.append(f"{s}: {e['policy']} is not in the IL5 initiative")
    elif not e.get('why_no_policy'):
        errors.append(f'{s}: name the policy that keeps public access off, or say why none applies')

# (4) The job and its detections.
j = reg['job']
play = open(os.path.join(INFRA, '..', j['playbook']), encoding='utf-8').read()
if f"hosts: {j['host_group']}" not in play or 'endpoint_posture.py' not in play or j['result_file'] not in play:
    errors.append('the playbook must run the posture script on the host group and write the result file')
src = [x for x in sources if f"monitor://{j['result_file']}" in (x.get('forward') or {}).get('inputs', {})]
if not src or f"[{j['sourcetype']}]" not in props:
    errors.append('the result file must be forwarded to Splunk with its sourcetype parsed')
for need in (j['sourcetype'], 'status="failed"', 'age_hours', 'public-network-disabled', 'PRIVATEENDPOINTS/DELETE', 'FlowStatus'):
    if need not in detections:
        errors.append(f'the endpoint detections must cover {need}')

if errors:
    sys.exit('\n'.join(errors))
print(f'{len(listed)} private endpoint services watched, {sum(1 for e in reg["endpoints"] if not e.get("delegated_to"))} resolved daily by the posture job')
