"""Write the Supplier Register wiki page from suppliers.yaml. GV-3.1.

Run from the repository root: python tools/suppliers/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Supplier-Register.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/suppliers'
reg = yaml.safe_load(open(os.path.join(HERE, 'suppliers.yaml'), encoding='utf-8'))
sup = reg['suppliers']
DECISION = {'proceed': 'Proceed', 'conditions': 'Proceed with conditions', 'pending': 'Not yet assessed', 'do not award': 'Do not award'}


def cap(s):
    return s[0].upper() + s[1:]


L = ['> **Notional system.** KESTREL is fictional. This page stands in for the supplier register in KESTREL\'s self-hosted Confluence and Jira. Its questionnaire dates, SPRS scores, findings, and keys are invented. The parent companies it records are real ownership changes.', '',
     '# KESTREL Supplier Register', '',
     'This register records every commercial supplier, the tier its reach puts it in, the assessment that came before its award, and when it is next reassessed. It also tracks every finding to closure and lists each self-hosted third-party product\'s record in the asset inventory.', '',
     '**NIST Control Mapping:** PM-30(1) (partial), SR-6 (partial), CM-8 (partial), held through GV-3.1.', '',
     '*Traces to GV-3.1.1, GV-3.1.2, GV-3.1.3, and GV-3.1.4.*', '',
     f'**How it is kept.** The register is generated from [`suppliers.yaml`]({SRC}/suppliers.yaml). A [check]({SRC}/check.py) in the Validate infrastructure workflow confirms that every contract in the Security Implementation Plan has a supplier or a recorded exclusion. It also confirms that each tier matches what the supplier can reach, that no supplier was awarded before its assessment, and that no reassessment or finding is overdue. The questionnaire and the tiering rules are set in the [Supply Chain Risk Management Plan](Supply-Chain-Risk-Management-Plan), Section 2. The supply chain lead reviews the whole register each year, through a recurring issue on the board.', '',
     '---', '', '## Suppliers', '',
     '| Supplier | Contracts | Reach | Tier | Decision | Awarded | Next reassessment |',
     '|---|---|---|---|---|---|---|']
for sid, s in sorted(sup.items(), key=lambda kv: (kv[1]['tier'], kv[1]['name'].lower().removeprefix('the '))):
    name = s['name'] + (f" ({s['parent']})" if s.get('parent') else '')
    nxt = str(s['next_reassessment']) if s.get('next_reassessment') else f"Before award, {s.get('owner')}"
    L.append(f"| {name} | {', '.join('Prime contract' if c == 'prime' else c for c in s['contracts'])} | {cap(', '.join(s['reach']))} | "
             f"{s['tier']} | {DECISION[s['decision']]} | {s.get('awarded') or 'Not yet'} | {nxt} |")
L += ['', '## Ownership and Foreign Influence', '',
      'The register records what each supplier reports about its ownership as a tiering input. The PSO and DCSA make any FOCI determination.', '',
      '| Supplier | What it reports |', '|---|---|']
for sid, s in sup.items():
    if s['foci'] not in ('None reported', 'Not yet asked'):
        L.append(f"| {s['name']} | {s['foci']} |")
L += ['', '## Conditions and Findings', '',
      '| Supplier | Item | Owner | Due | State |', '|---|---|---|---|---|']
for sid, s in sup.items():
    for c in s.get('conditions', []):
        L.append(f"| {s['name']} | Condition: {c['what']} | {c['owner']} | {c['due']} | {cap(c['state'])} |")
    for f in s.get('findings', []):
        state = cap(f['state']) + (f", {f['closure']}" if f.get('closure') else '')
        item = f"{f['jira']} ({f['severity']}): {f['summary']}"
        if f.get('decision'):
            item += f" Escalated {f['escalated']}: {f['decision']}" if f.get('escalated') else f" {f['decision']}"
        L.append(f"| {s['name']} | {item} | {f['owner']} | {f['due']} | {state} |")
L += ['', '## Third-Party Applications', '',
      'Each self-hosted third-party product is registered in the Jira Service Management Assets inventory once its supplier passes, beside the first-party applications. The records live in infra/inventory/applications.yaml and link to each supplier tier and contract here rather than restating them.', '',
      '| Assets key | Product | Version | Supplier | Where it runs | Owner | Mission criticality | Intake record |',
      '|---|---|---|---|---|---|---|---|']
inv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
for aid, a in inv['applications'].items():
    if a.get('origin') != 'third-party':
        continue
    who = 'Open source, admitted through the Artifactory catalog' if a['supplier'] == 'open-source' else sup[a['supplier']]['name']
    L.append(f"| {a['assets']} | {a['name']} | {a['version']} | {who} | {a['host']} | {a['product_owner']} | "
             f"{a['mission_criticality'].replace('-', ' ').capitalize()} | {a['intake'] or 'Predates Application Intake'} |")
L += ['', '## Contracts Relied On Another Way', '', '| Contract | Party | Why |', '|---|---|---|']
for x in reg['exclusions']:
    L.append(f"| {', '.join(x['contracts'])} | {x['party']} | {x['reason']} |")
page = '\n'.join(L) + '\n'

if '--check' in sys.argv:
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if current.replace('\r\n', '\n') != page:
        sys.exit('Supplier-Register.md is out of date. Run python tools/suppliers/wiki.py')
    print('the register page matches suppliers.yaml')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
