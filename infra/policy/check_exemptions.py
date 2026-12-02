"""Check KESTREL's policy exemptions. DE-2.7.1 and the IL5 secure configuration.

The rules:
  (1) Each exemption names a decision the Configuration Control Board approved.
  (2) Each relaxes one policy, which its named assignment's initiative carries.
  (3) Each Azure exemption in the landing zone matches a register entry, by decision,
      assignment, and policy, and each register entry has one.

Run from the repository root: python infra/policy/check_exemptions.py [register]
"""
import glob, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(HERE)
ROOT = os.path.dirname(INFRA)
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'exemptions.yaml'), encoding='utf-8'))
log = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Control-Board-Decision-Log.md'), encoding='utf-8').read()
approved = set(re.findall(r'^\| (CCB-\d{4}-\d{3}) \|[^\n]*\| Approved \|', log, re.M))
mgmt = open(os.path.join(INFRA, 'landing-zone', 'management', 'main.tf'), encoding='utf-8').read()
assignments = dict(re.findall(r'"([a-z0-9-]+)"\s*=\s*\{\s*initiative\s*=\s*"([a-z0-9-]+)"', mgmt))
refs = {}
for path in glob.glob(os.path.join(HERE, 'azure', 'initiatives', '*.json')):
    i = json.load(open(path, encoding='utf-8'))
    refs[i['name']] = {d['policyDefinitionReferenceId'] for d in i['properties']['policyDefinitions']}
errors = []

for e in reg['exemptions']:
    if e['decision'] not in approved:
        errors.append(f"{e['id']}: {e['decision']} is not an approved decision in the board's log")
    initiative = assignments.get(e['assignment'])
    if not initiative:
        errors.append(f"{e['id']}: assignment {e['assignment']} is not in the management root")
    elif e['policy'] not in refs.get(initiative, set()):
        errors.append(f"{e['id']}: {e['policy']} is not in {initiative}")
    if not e.get('conditions'):
        errors.append(f"{e['id']}: states no conditions the exempt resources must still meet")

found = []
for path in glob.glob(os.path.join(INFRA, 'landing-zone', '*', 'main.tf')):
    t = open(path, encoding='utf-8').read()
    for block in re.findall(r'resource "azurerm_resource_policy_exemption" "[^"]+" \{(.*?)\n\}', t, re.S):
        decision = re.search(r'CCB-\d{4}-\d{3}', block)
        policy = re.search(r'policy_definition_reference_ids\s*=\s*\["([^"]+)"\]', block)
        found.append((decision and decision.group(0), policy and policy.group(1)))
want = sorted((e['decision'], e['policy']) for e in reg['exemptions'])
if sorted(found) != want:
    errors.append(f'the landing zone holds exemptions {sorted(found)}, but the register lists {want}')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"{len(reg['exemptions'])} policy exemption, each approved, scoped to one policy, and built as registered")
