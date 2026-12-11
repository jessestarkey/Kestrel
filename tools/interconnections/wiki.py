"""Write the Interconnection Agreement Register wiki page from agreements.yaml. GV-5.6.

Run from the repository root: python tools/interconnections/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Interconnection-Agreement-Register.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/interconnections'
RB = 'https://github.com/jessestarkey/Kestrel/blob/main/infra/network/rulebase.yaml'
reg = yaml.safe_load(open(os.path.join(HERE, 'agreements.yaml'), encoding='utf-8'))


def cap(s):
    return s[0].upper() + s[1:]


L = ['> **Notional system.** KESTREL is fictional. This page stands in for the interconnection agreement register in KESTREL\'s self-hosted Confluence. Its counterpart signatories, dates, and agreement numbers are invented to show what a live register holds.', '',
     '# KESTREL Interconnection Agreement Register', '',
     'This register records every exchange that crosses KESTREL\'s authorization boundary, the agreement that governs it, and when that agreement is next reviewed. A party with no agreement is listed with the reason it needs none.', '',
     '**NIST Control Mapping:** CA-3 (full), CA-3(7) (partial), held through GV-5.6.', '',
     '*Traces to GV-5.6.1, GV-5.6.2, and GV-5.6.3.*', '',
     f'**How it is kept.** The register is generated from [`agreements.yaml`]({SRC}/agreements.yaml). A [check]({SRC}/check.py) in the Validate infrastructure workflow confirms that every flow crossing the boundary in the system description has an agreement or a recorded exclusion. It also confirms that each agreement names the [firewall rules]({RB}) that carry its flows, and that an expired agreement cannot leave its rule open. Signed copies are kept in Confluence and recorded in eMASS. The Program Office reviews every agreement each year, through a recurring issue on the board, and whenever either side changes.', '',
     '---', '', '## Agreements', '',
     '| Party | Instrument | Number | Flows | Firewall rules | Status | Next review or needed by |',
     '|---|---|---|---|---|---|---|']
for aid, a in reg['agreements'].items():
    if a['status'] == 'signed':
        status, when = f"Signed {a['signed']}", str(a['review_due'])
    else:
        status, when = cap(a['status']), f"Needed by {a['needed_by']}, {a['owner']}"
    L.append(f"| {cap(a['party'])} | {a['instrument']} | {a['number']} | {', '.join(a['flows'])} | "
             f"{', '.join('`' + r + '`' for r in a['rules'])} | {status} | {when} |")
L += ['', '## Terms of Each Agreement', '']
for aid, a in reg['agreements'].items():
    L += [f"### {cap(a['party'])}", '',
          f"- **Information:** {a['information']}.",
          f"- **Impact level:** {a['impact']}.",
          f"- **Interfaces:** {a['interfaces']}.",
          f"- **KESTREL's controls:** {a['kestrel_controls']}.",
          f"- **The other party's controls:** {a['party_controls']}.",
          f"- **Responsibilities:** {a['responsibilities']}",
          f"- **Onward exchanges:** {a['onward']}",
          f"- **Compromise notification:** {a['notification']}",
          f"- **Signatories:** {', '.join(a['signatories'])}."]
    if a.get('gate'):
        L.append(f"- **Until it is signed:** {a['gate']}")
    L.append('')
L += ['## Parties With No Interconnection Agreement', '',
      '| Party | Flows | Why |', '|---|---|---|']
for x in reg['exclusions']:
    L.append(f"| {x['party']} | {', '.join(x['flows']) or 'None'} | {x['reason']} |")
page = '\n'.join(L) + '\n'

if '--check' in sys.argv:
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if current.replace('\r\n', '\n') != page:
        sys.exit('Interconnection-Agreement-Register.md is out of date. Run python tools/interconnections/wiki.py')
    print('the register page matches agreements.yaml')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
