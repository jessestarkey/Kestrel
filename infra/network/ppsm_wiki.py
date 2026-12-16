"""Write the Ports, Protocols, and Services Matrix wiki page from ppsm.yaml. NE-2.12.2.

Run from the repository root: python infra/network/ppsm_wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Ports-Protocols-and-Services-Matrix.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/infra/network'
reg = yaml.safe_load(open(os.path.join(HERE, 'ppsm.yaml'), encoding='utf-8'))
BOUNDARY = {
    'bcap': 'Boundary Cloud Access Point',
    'iap': "DISA's internet access points",
    'disn-dc': "Data center hub's egress to DISN",
    'circuits': 'Dedicated circuits over DISN',
}
CAL = {'permitted': 'Permitted', 'permitted-with-mitigation': 'Permitted with mitigation'}
r, b = reg['registry'], reg['baseline']

L = ["> **Notional system.** KESTREL is fictional. This page stands in for the approved ports, protocols, and services baseline in KESTREL's self-hosted Confluence, and for its registration in the DoD PPSM Registry. The registry record and the Category Assurance List entries are notional.", '',
     '# KESTREL Ports, Protocols, and Services Matrix (PPSM)', '',
     'This matrix lists every port, protocol, and service that crosses a KESTREL boundary, with its justification, its Category Assurance List category, and its approver. It is the approved baseline the Configuration Management Plan names, and the record of what KESTREL registered in the DoD PPSM Registry under DoDI 8551.01.', '',
     '**NIST Control Mapping:** CM-7(3) (partial), held through NE-2.12.', '',
     '*Traces to NE-2.12.1 and NE-2.12.2.*', '',
     '---', '', '## Document Control', '',
     '| Field | Value |', '|---|---|',
     f"| Baseline Version | {b['version']} |",
     f"| Approved By | {b['approved_by']}, decision {b['decision']} |",
     f"| Registered | {r['registered']}, in the {r['network']} PPSM Registry, by {r['registered_by']} |",
     '| Classification / Handling | CUI |', '',
     f"**How it is kept.** The page is generated from [`ppsm.yaml`]({SRC}/ppsm.yaml). A [check]({SRC}/check_ppsm.py) in the Validate infrastructure workflow ties it to the firewall rule base and the circuits on every change. Every allow rule that reaches outside KESTREL needs an entry for each service it allows, at each boundary it crosses, and an entry whose rule is gone fails the check. A service the Category Assurance List restricts or bans cannot be approved. A new crossing is registered in the PPSM Registry before its rule merges, through the same merge request. From Phase 2, the pipeline also compares the deployed rules and observed reachability with this baseline.", '',
     '---', '', '## Matrix', '']
for key, name in BOUNDARY.items():
    rows = [e for e in reg['entries'] if e['boundary'] == key]
    if not rows:
        continue
    L += [f'### {name}', '', '| Entry | Service | Protocol / Port | Direction | Flows | CAL category | Mitigation | Justification | Owner |', '|---|---|---|---|---|---|---|---|---|']
    for e in rows:
        via = ', '.join(e.get('flows') or []) or 'Circuits ' + ', '.join(e['circuits'])
        L.append(f"| {e['id']} | {e['service']} | {e['protocol'].upper()} {e['port']} | {e['direction'].capitalize()} | {via} | "
                 f"{CAL[e['cal']]} | {e.get('mitigation', 'None needed')} | {e['justification']} | {e['owner']} |")
    L.append('')
L += ['## Crossings With Nothing to Register', '', '| Flow | Why |', '|---|---|']
L += [f"| {x['flow']} | {x['reason']} |" for x in reg.get('exclusions') or []]
L += ['', '## Pending Registrations', '', '| Flow | What is needed | Owner | Needed by |', '|---|---|---|---|']
L += [f"| {p['flow']} | {p['need']} | {p['owner']} | {p['needed_by']} |" for p in reg.get('pending') or []]
L += ['', '## Periodic Review', '',
      'The Security Team recertifies every entry each year with its owning team, from Phase 2, and removes any entry no longer justified. A new, changed, or retired crossing updates the registration and this baseline when it happens.']
page = '\n'.join(L) + '\n'

if '--check' in sys.argv:
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if current != page:
        sys.exit('Ports-Protocols-and-Services-Matrix.md is out of date. Run python infra/network/ppsm_wiki.py')
    print(f"The matrix page matches ppsm.yaml's {len(reg['entries'])} entries")
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
