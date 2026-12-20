"""Prove segmentation_drift.py finds each kind of drift and passes a faithful deployment.

The test builds a live export from the baseline itself, as ARM and Kubernetes would
return it, in a temporary folder outside the repository. It checks that the faithful
export passes, then breaks one thing at a time and expects the finding it should raise.
Run from the repository root: python infra/network/test_segmentation_drift.py
"""
import copy, json, os, shutil, subprocess, sys, tempfile
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(HERE, 'segmentation_drift.py')
sys.path.insert(0, HERE)
from segmentation_drift import DENY_ALL, baseline_policies  # noqa: E402

RULES = yaml.safe_load(open(os.path.join(HERE, 'nsg-rules.yaml'), encoding='utf-8'))
NS = os.path.join(ROOT, 'infra', 'kubernetes', 'namespaces')
SPOKE = 'mt1-prod'


def arm(spoke, rules):
    out = []
    for r in rules + [DENY_ALL]:
        p = {'priority': r['priority'], 'protocol': r['protocol'], 'access': r.get('access', 'Allow'), 'direction': 'Inbound',
             'sourcePortRange': '*'}
        for one, many, vals in (('sourceAddressPrefix', 'sourceAddressPrefixes', r['sources']),
                                ('destinationAddressPrefix', 'destinationAddressPrefixes', r['destinations']),
                                ('destinationPortRange', 'destinationPortRanges', r['ports'])):
            vals = [str(v) for v in vals]
            p[one if len(vals) == 1 else many] = vals[0] if len(vals) == 1 else vals
        out.append({'name': r['name'], 'properties': p})
    return {'name': f'nsg-{spoke}', 'properties': {'securityRules': out}}


NSGS = [arm(s, r) for s, r in RULES.items()]
POLICIES = [{'metadata': {'namespace': ns, 'name': name}, 'spec': spec} for (ns, name), spec in baseline_policies(NS, SPOKE).items()]
mine = next(n for n in NSGS if n['name'] == f'nsg-{SPOKE}')['properties']['securityRules']
first_allow = next(r for r in mine if r['properties']['access'] == 'Allow' and r['properties'].get('sourceAddressPrefix') != 'AzureLoadBalancer')
first_deny = next((r for r in mine if r['properties']['access'] == 'Deny' and r['name'] != 'deny-all-inbound'), None)


def edit_rule(name, **props):
    def f(nsgs, pols):
        for r in next(n for n in nsgs if n['name'] == f'nsg-{SPOKE}')['properties']['securityRules']:
            if r['name'] == name:
                r['properties'].update(props)
    return f


def drop_rule(name):
    def f(nsgs, pols):
        n = next(n for n in nsgs if n['name'] == f'nsg-{SPOKE}')
        n['properties']['securityRules'] = [r for r in n['properties']['securityRules'] if r['name'] != name]
    return f


def add_rule(nsgs, pols):
    next(n for n in nsgs if n['name'] == f'nsg-{SPOKE}')['properties']['securityRules'].append(
        {'name': 'temp-debug-any', 'properties': {'priority': 300, 'protocol': '*', 'access': 'Allow', 'direction': 'Inbound',
                                                  'sourceAddressPrefix': '*', 'destinationAddressPrefix': '*', 'destinationPortRange': '*'}})


def drop_policy(nsgs, pols):
    pols.remove(next(p for p in pols if p['metadata']['name'] == 'default-deny'))


def open_policy(nsgs, pols):
    next(p for p in pols if p['metadata']['name'] == 'default-deny')['spec'] = {'podSelector': {}, 'ingress': [{}]}


def add_policy(nsgs, pols):
    pols.append({'metadata': {'namespace': pols[0]['metadata']['namespace'], 'name': 'allow-all'}, 'spec': {'podSelector': {}, 'ingress': [{}]}})


def drop_spoke(nsgs, pols):
    nsgs.remove(next(n for n in nsgs if n['name'] == 'nsg-vdi'))


CASES = {
    'an allow rule nobody approved': (add_rule, 'unapproved-rule', True),
    'a rule widened to any source': (edit_rule(first_allow['name'], sourceAddressPrefix='*', sourceAddressPrefixes=None), 'widened-rule', True),
    'a rule opened to another port': (edit_rule(first_allow['name'], destinationPortRange='3389', destinationPortRanges=None), 'widened-rule', True),
    'the final deny removed': (drop_rule('deny-all-inbound'), 'missing-deny', True),
    'the final deny turned to an allow': (edit_rule('deny-all-inbound', access='Allow'), 'missing-deny', True),
    'an approved rule removed': (drop_rule(first_allow['name']), 'missing-rule', False),
    'a default-deny policy removed': (drop_policy, 'missing-policy', True),
    'a default-deny policy opened': (open_policy, 'changed-policy', True),
    'an allow-all policy added': (add_policy, 'unapproved-policy', True),
    'a spoke the export could not read': (drop_spoke, 'unread', True),
}
if first_deny:
    CASES['a vault deny turned to an allow'] = (edit_rule(first_deny['name'], access='Allow'), 'missing-deny', True)

tmp = tempfile.mkdtemp()
failed = []
try:
    def run(nsgs, pols):
        n, p, rep = (os.path.join(tmp, x) for x in ('nsgs.json', 'policies.json', 'report.json'))
        json.dump({'items': nsgs}, open(n, 'w', encoding='utf-8'))
        json.dump({'items': pols}, open(p, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, SCRIPT, '--nsgs', n, '--policies', f'{SPOKE}={p}', '--report', rep], capture_output=True, text=True)
        return r.returncode, json.load(open(rep, encoding='utf-8'))['findings'] if os.path.exists(rep) else [], r.stdout + r.stderr

    code, found, out = run(copy.deepcopy(NSGS), copy.deepcopy(POLICIES))
    if code or found:
        failed.append(f'the faithful deployment: {out.strip()[:400]}')
    if not POLICIES:
        failed.append(f'{SPOKE} has no network policies to compare')
    for name, (edit, kind, fails) in CASES.items():
        nsgs, pols = copy.deepcopy(NSGS), copy.deepcopy(POLICIES)
        edit(nsgs, pols)
        code, found, out = run(nsgs, pols)
        if kind not in {f['kind'] for f in found} or bool(code) != fails:
            failed.append(f'{name}: expected {kind} (failing={fails}), got exit {code}: {out.strip()[:300]}')
        else:
            print(f'found: {name}')
finally:
    shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit('\n'.join(failed))
print(f'A faithful deployment passes, and {len(CASES)} drifts are found')
