"""Check KESTREL's Azure Policy definitions and initiatives before they deploy.

Each definition must carry the fields Azure requires, an effect parameter the rule
uses, and only parameters its rule references. Each initiative must reference
definitions that exist and pass only parameters those definitions declare.

Run from the repository root: python infra/policy/azure/check.py
"""
import glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODES = {'All', 'Indexed', 'Microsoft.KeyVault.Data', 'Microsoft.Kubernetes.Data'}
EFFECTS = {'Audit', 'Deny', 'Disabled', 'AuditIfNotExists', 'DeployIfNotExists', 'Modify', 'Append', 'DenyAction'}
errors = []


def load(path):
    try:
        return json.load(open(path, encoding='utf-8'))
    except json.JSONDecodeError as e:
        errors.append(f'{path}: not valid JSON, {e}')
        return None


defs = {}
for path in sorted(glob.glob(os.path.join(HERE, 'definitions', '*.json'))):
    body = load(path)
    if body is None:
        continue
    name, p = body.get('name'), body.get('properties', {})
    where = os.path.relpath(path, HERE)
    if name != os.path.basename(path)[:-5]:
        errors.append(f'{where}: name {name!r} does not match the file name')
    for k in ('displayName', 'description', 'mode', 'parameters', 'policyRule'):
        if k not in p:
            errors.append(f'{where}: missing properties.{k}')
    if p.get('mode') not in MODES:
        errors.append(f"{where}: mode {p.get('mode')!r} is not one Azure accepts")
    if len(p.get('displayName', '')) > 128:
        errors.append(f'{where}: displayName is longer than 128 characters')
    # A deployIfNotExists rule embeds an ARM template whose own parameters() calls are not
    # policy parameters, so the template is left out before the rule is scanned.
    scanned = json.loads(json.dumps(p.get('policyRule', {})))
    deployment = scanned.get('then', {}).get('details', {}).get('deployment', {}).get('properties', {})
    deployment.pop('template', None)
    rule = json.dumps(scanned)
    used = set(re.findall(r"parameters\('([^']+)'\)", rule))
    declared = set(p.get('parameters', {}))
    for missing in used - declared:
        errors.append(f'{where}: rule uses parameter {missing!r} it does not declare')
    for unused in declared - used:
        errors.append(f'{where}: declares parameter {unused!r} its rule never uses')
    eff = p.get('parameters', {}).get('effect', {})
    for v in eff.get('allowedValues', []) + [eff.get('defaultValue')]:
        if v not in EFFECTS:
            errors.append(f'{where}: effect value {v!r} is not an Azure Policy effect')
    if 'if' not in p.get('policyRule', {}) or 'then' not in p.get('policyRule', {}):
        errors.append(f'{where}: policyRule needs both if and then')
    defs[name] = p

for path in sorted(glob.glob(os.path.join(HERE, 'initiatives', '*.json'))):
    body = load(path)
    if body is None:
        continue
    where = os.path.relpath(path, HERE)
    p = body.get('properties', {})
    declared = set(p.get('parameters', {}))
    used = set()
    for ref in p.get('policyDefinitions', []):
        target = ref.get('policyDefinitionName')
        if target not in defs:
            errors.append(f'{where}: references {target!r}, which has no definition')
            continue
        for pname, pval in ref.get('parameters', {}).items():
            if pname not in defs[target].get('parameters', {}):
                errors.append(f'{where}: passes {pname!r} to {target}, which does not declare it')
            used |= set(re.findall(r"parameters\('([^']+)'\)", json.dumps(pval)))
    for missing in used - declared:
        errors.append(f'{where}: uses parameter {missing!r} it does not declare')
    for unused in declared - used:
        errors.append(f'{where}: declares parameter {unused!r} it never passes on')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(defs)} definitions and their initiatives are consistent')
