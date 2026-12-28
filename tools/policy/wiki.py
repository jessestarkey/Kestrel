"""Write the System Security Policy page, and the charter's mapping table, from framework.yaml. GV-1.1.
Write the Rules of Behavior page from rules-of-behavior.yaml. GV-2.4.1.

The policy page is the whole of KESTREL's policy tier. The Governance Program Charter's
Section 1 table, between its markers, lists each document with its tier and families. The
rules page is what every user signs, so it carries the version each acknowledgment names.

Run from the repository root: python tools/policy/wiki.py
With --check, it fails if the committed page or table differs from what it would write.
"""
import os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
OUT = os.path.join(WIKI, 'System-Security-Policy.md')
RULES_OUT = os.path.join(WIKI, 'Rules-of-Behavior.md')
CHARTER = os.path.join(WIKI, 'Governance-Program-Charter.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/policy'
START, END = '<!-- policy-map:start -->', '<!-- policy-map:end -->'
fw = yaml.safe_load(open(os.path.join(HERE, 'framework.yaml'), encoding='utf-8'))
rob = yaml.safe_load(open(os.path.join(HERE, 'rules-of-behavior.yaml'), encoding='utf-8'))
docs, scope, pol = fw['documents'], fw['scope'], fw['policy']
FAMILY = {'AC': 'Access control', 'AT': 'Awareness and training', 'AU': 'Audit and accountability',
          'CA': 'Assessment, authorization, and monitoring', 'CM': 'Configuration management', 'CP': 'Contingency planning',
          'IA': 'Identification and authentication', 'IR': 'Incident response', 'MA': 'Maintenance', 'MP': 'Media protection',
          'PE': 'Physical and environmental protection', 'PL': 'Planning', 'PM': 'Program management', 'PS': 'Personnel security',
          'PT': 'PII processing and transparency', 'RA': 'Risk assessment', 'SA': 'System and services acquisition',
          'SC': 'System and communications protection', 'SI': 'System and information integrity', 'SR': 'Supply chain risk management'}


def link(k):
    d = docs[k]
    return f"[{d['title']}]({d['page']})" if d.get('page') else d['title']


def bound(d, kind):
    v = d[kind]
    return 'All' if v == 'all' else ', '.join(scope[kind][x].split(',')[0] for x in v)


L = ['> **Notional system.** KESTREL is fictional. This page stands in for the signed policy in KESTREL\'s self-hosted Confluence. Its statements, dates, and signature are invented to show a completed system security policy.', '',
     f"# {pol['name']}", '',
     f"This policy is the top tier of KESTREL's security documentation. It states what KESTREL requires, and the standards and procedures beneath it state the values and the steps. It sits beneath DoD issuances and {fw['parent']['name'][0].lower() + fw['parent']['name'][1:]}, and nothing in it relaxes either.", '',
     '**NIST Control Mapping:** PM-1 (partial), and the policy half of AC-1, AT-1, AU-1, CA-1, CM-1, CP-1, IA-1, IR-1, MA-1, MP-1, PL-1, RA-1, SA-1, SC-1, SI-1, and SR-1, held through GV-1.1.', '',
     '*Traces to GV-1.1.1, GV-1.1.2, and GV-1.1.3.*', '',
     '| Field | Value |', '|---|---|',
     f"| Version | {pol['version']}, signed {pol.get('signed', pol['issued'])} |", f"| Issued | {pol['issued']} |", f"| Signed by | {pol['signed_by']} |",
     f"| Sits beneath | {fw['parent']['name']}, and DoD issuances |",
     f"| Review | {pol['review']} |", '| Classification / Handling | Notional, Unclassified |', '']
if pol.get('history'):
    L += ['### Version History', '', '| Version | Date | Author | Description of Changes |', '|---|---|---|---|']
    L += [f"| {h['version']} | {h['date']} | {h['author']} | {h['change']} |" for h in pol['history']]
    L += ['']
L += [
     f"**How it is kept.** This page is generated from [`framework.yaml`]({SRC}/framework.yaml). A [check]({SRC}/check.py) in the Validate infrastructure workflow traces every statement to the policy and procedures row for its family in the [SCTM](https://github.com/jessestarkey/Kestrel/blob/main/docs/05-sctm/index.md). It fails when a family in the SCTM has no statement, or when the SCTM and this policy name different documents for a family. A retailoring of the control set therefore shows which statements must change.", '',
     '---', '', '## 1. Tiers', '',
     'KESTREL\'s documents sit in three tiers. Each document cites the tier directly above it by name and version.', '',
     '| Tier | What it is | Approved by | Cites |', '|---|---|---|---|']
for k, t in sorted(fw['tiers'].items(), key=lambda kv: kv[1]['rank']):
    L.append(f"| {k.capitalize()} | {t['is']} | {t['approved_by']} | {t['cites']} |")
L += ['', 'A standard states an assessable mandatory value, while a procedure states steps. A policy a machine can enforce is also written as code, and the code cites the document it enforces.', '',
      '---', '', '## 2. Scope and Applicability', '',
      'This policy binds every location and every population below. A standard or procedure may narrow its scope but never widen it.', '',
      '| Location | What it covers |', '|---|---|']
L += [f"| {k} | {v} |" for k, v in scope['locations'].items()]
L += ['', '| Population | Who it covers |', '|---|---|']
L += [f"| {k} | {v} |" for k, v in scope['populations'].items()]
L += ['', f"**Control-system enclave.** The `{scope['enclaves']['control-system']}` location is the control-system enclave, and this policy binds it by name.", '',
      f"**Air-gapped enclave.** {scope['enclaves']['air-gapped']}", '',
      '**Outside this policy.**', '']
L += [f"- {x}" for x in scope['excluded']]
L += ['', '---', '', '## 3. Policy Statements', '',
      'Each statement covers one control family. The documents named beside it hold the procedures that carry it out.', '',
      '| Family | Statement | Procedures |', '|---|---|---|']
for f, s in fw['statements'].items():
    if s.get('holder'):
        L.append(f"| {f}: {FAMILY[f]} | Held outside KESTREL. | {s['holder']} |")
    else:
        L.append(f"| {f}: {FAMILY[f]} | {s['statement']} | {', '.join(link(p) for p in s['procedures'])} |")
L += ['', '---', '', '## 4. Document Register', '',
      'Every document in the framework, with its tier, owner, and scope.', '',
      '| Document | Tier | Owner | Locations | Populations |', '|---|---|---|---|---|']
for k, d in docs.items():
    if k == 'policy':
        continue
    L.append(f"| {link(k)} | {d['tier'].capitalize()} | {d.get('owner', '')} | {bound(d, 'locations')} | {bound(d, 'populations')} |")
listed = [(k, p) for k, d in docs.items() for p in d.get('procedure_list') or []]
if listed:
    L += ['', 'Each standard also lists the runbooks and procedures beneath it that carry their own page, with the owner, the approver, and the date the next review is due.', '',
          '| Procedure | Under | Owner | Approver | Review due |', '|---|---|---|---|---|']
    L += [f"| [{p['title']}]({p['page']}) | {link(k)} | {p['owner']} | {p['approver']} | {p['review_due']} |" for k, p in listed]
L += ['', '---', '', '## Approval', '',
      f"Signed by {pol['signed_by']}, {pol['issued']}." + (f" Version {pol['version']} signed {pol['signed']}." if pol.get('signed') else ''), '',
      '**Circulated To:** the steering committee, the Configuration Control Board, every document owner, and every team lead.', '']
page = '\n'.join(L)

fams = {}
for f, s in fw['statements'].items():
    for p in s.get('procedures', []):
        fams.setdefault(p, []).append(f)
rows = ['| Document | Tier | Control families it carries |', '|---|---|---|']
for k, d in docs.items():
    if k == 'policy':
        rows.append(f"| {link(k)} | Policy | Every family, as Section 3 of the policy maps |")
    else:
        carried = fams.get(k, []) + [f'{f} (supporting)' for f in d.get('supports', [])]
        rows.append(f"| {link(k)} | {d['tier'].capitalize()} | {', '.join(carried) or d.get('note', '')} |")
charter = open(CHARTER, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in charter else '\n'
new_charter = re.sub(re.escape(START) + r'.*?' + re.escape(END),
                     lambda _: START + nl + nl.join(rows) + nl + END, charter, flags=re.S)

WHO = {'government': 'Government staff', 'performer': 'Performer and subcontractor staff', 'cssp': 'CSSP analysts',
       'penetration-tester': 'Penetration testers', 'vendor': 'Vendor support engineers', 'partner': 'Partner nation users'}
R = ['> **Notional system.** KESTREL is fictional. This page stands in for the rules of behavior in KESTREL\'s self-hosted Confluence. Its approval and dates are invented to show a completed set of rules.', '',
     f"# {rob['name']}", '',
     "These rules state what every person with a KESTREL account agrees to do and not do. Each person signs them before their account is enabled, again each year, and again within 30 days of each new version. The [Governance Program Charter](Governance-Program-Charter), Section 7, sets how signatures are collected and what follows a lapse or a breach.", '',
     '**NIST Control Mapping:** PL-4 (full) and PL-4(1) (full), held through GV-2.4.', '',
     '*Traces to GV-2.4.1.*', '',
     '## Document Control', '',
     '| Field | Value |', '|---|---|',
     f"| Rules Version | {rob['version']} |", f"| Date | {rob.get('reviewed', rob['approved'])} |", f"| Effective | {rob['effective']} |",
     f"| Prepared By | KESTREL {rob['owner']} |", f"| Approved By | The AO, under {rob['decision']} |",
     '| Classification / Handling | Notional, Unclassified |', '',
     '### Version History', '',
     '| Version | Date | Author | Description of Changes |', '|---|---|---|---|']
R += [f"| {h['version']} | {h['date']} | {h['author']} | {h['change']} |" for h in rob['history']]
R += ['', f"**How it is kept.** This page is generated from [`rules-of-behavior.yaml`]({SRC}/rules-of-behavior.yaml). A [check]({SRC}/check_rules.py) in the Validate infrastructure workflow confirms the rules cover every topic PL-4 and PL-4(1) name, and that every population has a way to sign.", '',
     '---', '', '## The Rules', '', 'As a KESTREL user, you agree to these rules:', '']
R += [f"{n}. {r['text']} ({r['id']})" for n, r in enumerate(rob['rules'], 1)]
R += ['', '---', '', '## Acknowledgment', '',
      f"> {' '.join(rob['acknowledgment'].format(version=rob['version']).split())}", '',
      ' '.join(rob['consequence'].split()), '',
      '---', '', '## How to Sign', '',
      'Each signature is validated by an ISSO before it is recorded, and the record names the version signed. After enrollment, a user signs each new version through the Rules of Behavior Acknowledgment request in the service desk.', '',
      '| Who | How their signature reaches KESTREL before access |', '|---|---|']
R += [f"| {WHO.get(k, k)} | {v} |" for k, v in rob['signing'].items()]
R += ['', '---', '', '## Approval', '',
      f"Approved by {rob['approved_by']}, {rob['approved']}, under {rob['decision']}. Effective {rob['effective']}.", '']
rules_page = '\n'.join(R)

if '--check' in sys.argv:
    bad = []
    if (open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else '').replace('\r\n', '\n') != page:
        bad.append('System-Security-Policy.md')
    if (open(RULES_OUT, encoding='utf-8').read() if os.path.exists(RULES_OUT) else '').replace('\r\n', '\n') != rules_page:
        bad.append('Rules-of-Behavior.md')
    if START not in charter or new_charter != charter:
        bad.append('the charter\'s policy map')
    if bad:
        sys.exit(f"{' and '.join(bad)} out of date. Run python tools/policy/wiki.py")
    print('the policy page, the rules page, and the charter\'s map match their sources')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    open(RULES_OUT, 'w', encoding='utf-8', newline='\n').write(rules_page)
    open(CHARTER, 'w', encoding='utf-8', newline='').write(new_charter)
    print(f'wrote {os.path.relpath(OUT, ROOT)}, {os.path.relpath(RULES_OUT, ROOT)}, and the charter\'s map')
