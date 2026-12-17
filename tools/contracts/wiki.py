"""Write the Contract Security Register wiki page from clauses.yaml and contracts.yaml. GV-3.2.

Run from the repository root: python tools/contracts/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Contract-Security-Register.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/contracts'
lib = yaml.safe_load(open(os.path.join(HERE, 'clauses.yaml'), encoding='utf-8'))
rec = yaml.safe_load(open(os.path.join(HERE, 'contracts.yaml'), encoding='utf-8'))
sup = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml'), encoding='utf-8'))['suppliers']
nist = lib['nist_800_171']


def day(v):
    return str(rec['deliveries'].get(v, v)) if isinstance(v, str) else str(v)


def party(c):
    s = c.get('supplier')
    if not s:
        return c['party']
    return ' and '.join(sup[x]['name'] for x in ([s] if isinstance(s, str) else s))


L = ['> **Notional system.** KESTREL is fictional. This page stands in for the clause library and contract records in KESTREL\'s self-hosted Confluence and Jira. The regulatory clauses are real. The KESTREL clause numbers, modifications, subcontractors, and certificates are invented.', '',
     '# KESTREL Contract Security Register', '',
     'This register lists every security clause KESTREL\'s contracts can carry, the clause sets each contract must carry, and the record of checking them. It also records each party that holds KESTREL\'s CUI on its own systems and the verification made before any was shared.', '',
     '**NIST Control Mapping:** SA-4 (partial), SA-9 (partial), SR-3(3) (full), SR-5 (partial), SR-8 (full), and PM-17 (full), with the SA-4 and SA-9 enhancements the library carries, held through GV-3.2.', '',
     '*Traces to GV-3.2.1, GV-3.2.2, GV-3.2.3, and GV-3.2.4.*', '',
     f'**How it is kept.** The page is generated from [`clauses.yaml`]({SRC}/clauses.yaml) and [`contracts.yaml`]({SRC}/contracts.yaml). A [check]({SRC}/check.py) in the Validate infrastructure workflow confirms that every contract in the Security Implementation Plan carries the clause sets its kinds require, and that every clause the contracting table names is in the library. It also confirms each executed contract was verified after award and reviewed within the year, and that every CUI holder was verified before CUI was shared. The rules are set in the [Supply Chain Risk Management Plan](Supply-Chain-Risk-Management-Plan), Section 3.', '',
     '---', '', '## Clause Sets', '',
     '| Set | Applies to |', '|---|---|']
L += [f'| {k} | {v} |' for k, v in lib['sets'].items()]
L += ['', '## Clause Library', '',
      'A clause marked for flow-down goes into every subcontract that touches KESTREL components or information. The full text of each KESTREL clause is held in Confluence with the contracting officer and program counsel.', '',
      '| Clause | Title | Set | Flows down |', '|---|---|---|---|']
for k, c in lib['clauses'].items():
    title = c['title'] + (f" ({c['date']})" if c.get('date') else '')
    L.append(f"| {k} | {title} | {c['set']} | {'Yes' if c['flowdown'] else 'No'} |")
L += ['', f"**NIST SP 800-171 revision.** Contracts carrying DFARS 252.204-7012 hold suppliers to Revision {nist['revision']}. The basis is {nist['basis']}. {nist['rev3']}", '',
      '---', '', '## Contracts', '',
      '| Contract | Party | Clause sets | Specific clauses | Executed | Verified | Modification | Last review | Next review |',
      '|---|---|---|---|---|---|---|---|---|']
for k, c in rec['contracts'].items():
    m = c.get('modification')
    mod = f"{m['id']}, adds {', '.join(m['adds'])}, accepted {day(m['accepted'])}" if m else ''
    r = c.get('review') or {}
    last = (f"{r['held']}, {'met' if r['result'] == 'met' else 'finding ' + ', '.join(r['findings'])}" if r else '')
    verified = c.get('verified') or (f"Awaiting {c['awaiting'][0].lower() + c['awaiting'][1:]}" if c.get('awaiting') else 'Before award')
    L.append(f"| {'Prime contract' if k == 'prime' else k} | {party(c)} | {', '.join(c['carries']) or 'None'} | {', '.join(c.get('specific') or []) } | "
             f"{c.get('executed') or 'Not yet'} | {verified} | {mod} | {last} | {r.get('next', '')} |")
L += ['', '## Flow-Down to Subcontracts', '', '| Contract | Subcontractor | Holds CUI | Flow-down verified |', '|---|---|---|---|']
for k, c in rec['contracts'].items():
    for s in c.get('subcontracts') or []:
        L.append(f"| {'Prime contract' if k == 'prime' else k} | {s['party']} | {'Yes' if s['holds_cui'] else 'No'} | {s['flowed']} |")
L += ['', '## CUI on External Systems', '',
      'Each party below holds KESTREL\'s CUI on its own systems. Before any CUI was shared, the supply chain lead confirmed its NIST SP 800-171 assessment in SPRS and its CMMC Level 2 certificate.', '',
      '| Party | Contract | What it holds | SPRS assessment | CMMC Level 2 | Last affirmed | Verified | CUI first shared |',
      '|---|---|---|---|---|---|---|---|']
for h in rec['cui_holders']:
    cm = h['cmmc']
    L.append(f"| {h['party']} | {'Prime contract' if h['contract'] == 'prime' else h['contract']} | {h['holds']} | {h['sprs_assessment']} | "
             f"{cm['certified']} to {cm['expires']} | {cm['affirmed']} | {h['verified']} | {h['shared']} |")
page = '\n'.join(L) + '\n'

if '--check' in sys.argv:
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if current.replace('\r\n', '\n') != page:
        sys.exit('Contract-Security-Register.md is out of date. Run python tools/contracts/wiki.py')
    print('the register page matches clauses.yaml and contracts.yaml')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
