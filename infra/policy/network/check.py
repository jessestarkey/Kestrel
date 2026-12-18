"""Check KESTREL's network policy verification. AP-2.17.1 and AP-2.17.2.

The rules:
  (1) The pipeline's manifest gate runs this folder's Conftest policy over the release
      beside the approved namespaces, and the policy treats the same folder as approved.
  (2) Every approved namespace file defines its namespace with a team label, and holds a
      policy in that namespace denying all traffic both ways.
  (3) Admission refuses a pod in a team-labeled namespace with no such policy. The
      constraint denies and checks pods, the template judges the same team label, and
      Gatekeeper syncs namespaces and network policies for it to read.
  (4) A merge request that changes the namespaces or the flow map gets a rule-by-rule
      diff against its merge base on the merge request, as a warning. AP-2.17.2.

Run from the repository root:
  python infra/policy/network/check.py [policy-gate template] [namespaces dir] [constraint] [sync config]
"""
import glob, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(INFRA)
ADM = os.path.join(INFRA, 'kubernetes', 'admission')
args = sys.argv[1:] + [None] * 4
gate_path = args[0] or os.path.join(INFRA, 'pipeline', 'templates', 'policy-gate.gitlab-ci.yml')
ns_dir = args[1] or os.path.join(INFRA, 'kubernetes', 'namespaces')
constraint_path = args[2] or os.path.join(ADM, 'policies', 'constraints', 'default-deny.yaml')
sync_path = args[3] or os.path.join(ADM, 'sync.yaml')
NS_REL = 'infra/kubernetes/namespaces'
TEAM = 'kestrel.mil/team'
errors = []

# (1) The pipeline gate.
gate = yaml.safe_load(open(gate_path, encoding='utf-8'))
script = ' '.join((gate.get('.policy-gate-manifests') or {}).get('script', []))
want = f'conftest test --combine --policy infra/policy/network --namespace network "$MANIFESTS" {NS_REL}'
if want not in script:
    errors.append(f'policy gate: its manifest job must run {want}')
rego = open(os.path.join(HERE, 'network.rego'), encoding='utf-8').read()
if f'approved_prefix := "{NS_REL}/"' not in rego:
    errors.append(f'network.rego: must treat {NS_REL}/ as the approved namespaces')


# (2) The approved namespaces.
def default_deny(p):
    s = p.get('spec') or {}
    return (s.get('podSelector') == {} and sorted(s.get('policyTypes') or []) == ['Egress', 'Ingress']
            and not s.get('ingress') and not s.get('egress'))


files = sorted(glob.glob(os.path.join(ns_dir, '*', '*.yaml')))
if not files:
    errors.append(f'{ns_dir}: no approved namespaces')
for path in files:
    rel = os.path.relpath(path, ns_dir)
    docs = [d for d in yaml.safe_load_all(open(path, encoding='utf-8')) if d]
    names = [d['metadata']['name'] for d in docs if d.get('kind') == 'Namespace']
    if len(names) != 1:
        errors.append(f'{rel}: must define exactly one namespace')
        continue
    ns = names[0]
    labels = next(d for d in docs if d.get('kind') == 'Namespace')['metadata'].get('labels') or {}
    if not labels.get(TEAM):
        errors.append(f'{rel}: namespace {ns} has no {TEAM} label, so admission would not judge its pods')
    if not any(d.get('kind') == 'NetworkPolicy' and d['metadata'].get('namespace') == ns and default_deny(d) for d in docs):
        errors.append(f'{rel}: namespace {ns} has no policy denying all traffic both ways')

# (3) Admission.
c = yaml.safe_load(open(constraint_path, encoding='utf-8'))
tpl = open(os.path.join(ADM, 'policies', 'templates', 'default-deny.yaml'), encoding='utf-8').read()
kind = re.search(r'kind: (\w+)\n\s+targets', tpl)
if c.get('kind') != (kind.group(1) if kind else None):
    errors.append('admission: the default-deny constraint does not use the default-deny template')
if c.get('spec', {}).get('enforcementAction') != 'deny' or not any(
        'Pod' in k.get('kinds', []) for k in c.get('spec', {}).get('match', {}).get('kinds', [])):
    errors.append('admission: the default-deny constraint must deny and check pods')
if f'labels["{TEAM}"]' not in tpl:
    errors.append(f'admission: the default-deny template must judge namespaces by the {TEAM} label')
sync = yaml.safe_load(open(sync_path, encoding='utf-8'))
synced = {(s.get('group'), s.get('kind')) for s in sync.get('spec', {}).get('sync', {}).get('syncOnly', [])}
for need in (('', 'Namespace'), ('networking.k8s.io', 'NetworkPolicy')):
    if need not in synced:
        errors.append(f'admission: Gatekeeper must sync {need[1]} for the default-deny rule to read')

# (4) The pre-deploy diff. AP-2.17.2.
diff = gate.get('.network-policy-diff') or {}
rule = (diff.get('rules') or [{}])[0]
if 'merge_request_event' not in str(rule.get('if')) or not {f'{NS_REL}/**/*', 'infra/network/flows.yaml'} <= set(rule.get('changes') or []):
    errors.append('policy gate: the network policy diff must run on every merge request that changes the namespaces or the flow map')
if (diff.get('allow_failure') or {}).get('exit_codes') != [3]:
    errors.append('policy gate: the network policy diff warns with exit code 3 and fails on any other error')
if f'infra/policy/network/policy_diff.py base/{NS_REL} {NS_REL}' not in ' '.join(diff.get('script') or []):
    errors.append('policy gate: the network policy diff must compare the merge base\'s namespaces with the merge request\'s')
if not (diff.get('artifacts') or {}).get('expose_as'):
    errors.append('policy gate: the network policy diff must show its report on the merge request')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'the manifest gate checks each release against {len(files)} approved namespaces, each denying by default '
      'with a team label, and admission refuses a pod whose namespace has lost that policy')
