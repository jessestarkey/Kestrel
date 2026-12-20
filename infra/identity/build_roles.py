"""Write the AMP Appendix's privileged role catalog table from roles.yaml. ID-4.1.

The table lists every privileged group, its tier, its owning team, the surfaces it
reaches, how it is activated, and the roles it holds. With --check, it fails if the
AMP's table differs from what it would write.

Run from the repository root: python infra/identity/build_roles.py [--check]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
AMP = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Account-Management-Plan.md')
START, END = '<!-- roles:start -->', '<!-- roles:end -->'
ACT = {'pim-group': 'PIM for Groups', 'pim-azure': 'PIM for Azure resources', 'cyberark': 'CyberArk checkout', 'standing': 'Standing'}
reg = yaml.safe_load(open(os.path.join(HERE, 'roles.yaml'), encoding='utf-8'))

rows = ['| Group | Tier | Team | Surfaces | Activation | Roles |', '|---|---|---|---|---|---|']
for g in reg['groups']:
    roles = ', '.join(r.replace('/', ': ', 1) for r in g['roles'])
    tier = {'tier0': 'Tier 0', 'tier1': 'Tier 1'}[g['tier']]
    where = ', '.join(g['surfaces']) + (', except ' + ', '.join(g['excludes']) if g.get('excludes') else '')
    rows.append(f"| {g['group']} | {tier} | {g['team']} | {where} | {ACT[g['jit']]} | {roles} |")
PLATFORM = {'entra': 'Entra ID', 'azure': 'Azure', 'aks': 'AKS', 'cyberark': 'CyberArk', 'splunk': 'Splunk', 'gitlab': 'GitLab', 'veeam': 'Veeam'}
refused = [f"| {PLATFORM[p]} | {e['role']} | {e['reason']} |" for p, es in reg['platform_roles'].items() for e in es if not e['adopted']]
PLATFORM['soar'] = 'Splunk SOAR'
PLATFORM['defender'] = 'Defender XDR'
custom = ['| Platform | Role | Fills | Holds | Leaves out |', '|---|---|---|---|---|']
for p, cs in reg.get('custom_roles', {}).items():
    for c in cs:
        perms = c.get('permissions', {})
        holds = ', '.join(c.get('capabilities', [])) or (', '.join(perms) if isinstance(perms, list) else ', '.join(f"{o} ({', '.join(v)})" for o, v in perms.items()))
        holds += ', in ' + ', '.join(c['device_groups']) + ' only' if c.get('device_groups') else ''
        holds += ', writing only to ' + ', '.join(c['app_write']) if c.get('app_write') else ''
        holds += ', in ' + ', '.join(c['repositories']) + ' only' if c.get('repositories') else ''
        custom.append(f"| {PLATFORM[p]} | {c['role']} | {c['fills']} | {holds} | {', '.join(c['left_out'])} |")
table = '\n'.join(rows + ['', 'Custom privileged roles (ID-4.1.2):', ''] + custom + ['', 'Built-in roles not adopted:', '', '| Platform | Role | Reason |', '|---|---|---|'] + refused)

text = open(AMP, encoding='utf-8').read()
a, b = text.index(START) + len(START), text.index(END)
new = text[:a] + '\n' + table + '\n' + text[b:]
if '--check' in sys.argv:
    if new != text:
        sys.exit('the AMP role catalog is stale: run python infra/identity/build_roles.py')
    print(f"the AMP role catalog matches roles.yaml ({len(reg['groups'])} groups)")
else:
    open(AMP, 'w', encoding='utf-8', newline='\n').write(new)
    print(f"wrote {len(reg['groups'])} groups to the AMP")
