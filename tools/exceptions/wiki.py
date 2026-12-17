"""Write the Policy Exception Register page from every register register.yaml indexes. GV-2.2.2.

The page lists every exception KESTREL holds, wherever it is held, with its owner,
approver, and end date. It carries no count of days, so it changes only when a register
does, not when the clock moves. check.py reports what ends soon.

Run from the repository root: python tools/exceptions/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exceptions as X  # noqa: E402

ROOT = X.ROOT
OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Policy-Exception-Register.md')
BLOB = 'https://github.com/jessestarkey/Kestrel/blob/main/'
reg = X.load()
items = X.entries(reg)


def cell(v):
    return ' '.join(str(v).split()).replace('|', '/') if v not in (None, '') else 'None'


L = ['> **Notional system.** KESTREL is fictional. This page stands in for the exception register in KESTREL\'s self-hosted Jira Service Management. The exceptions it lists are notional.', '',
     '# Policy Exception Register', '',
     'This page lists every exception to a KESTREL policy, standard, or procedure, wherever it is held. An exception a gate or scan reads stays in that tool\'s own register, beside the rule it relaxes. Every other exception is held in the policy register. The [Governance Program Charter](Governance-Program-Charter), Section 5, sets how an exception is requested, approved, and ended.', '',
     '**NIST Control Mapping:** None. The SABER leaves Policy Exception Management unmapped.', '',
     '*Traces to GV-2.2.1 and GV-2.2.2.*', '',
     f"**How it is kept.** This page is generated from [`register.yaml`]({BLOB}tools/exceptions/register.yaml) and the registers it indexes. A [check]({BLOB}tools/exceptions/check.py) in the Validate infrastructure workflow fails when an exception passes its end date, runs longer than {reg['max_days'] // 365} year from its approval, or lacks its owner, approver, or compensating measures. It reports each exception that ends within {reg['notice_days']} days, so the owner can remediate, re-justify, or escalate it in time. It also fails when an exception-shaped list appears anywhere in the repository outside this index.", '',
     '---', '', '## Requesting an Exception', '',
     f"Every exception starts as a {reg['request']['request_type']} request in the {reg['request']['service_desk']}. It records these fields: {', '.join(reg['request']['fields'])}. A request missing its {' or its '.join(f.lower() for f in reg['request']['refuse_without'])} is refused. The {reg['request']['scored_by']} scores the risk, and approval follows Risk Acceptance Process (`RK-1.4`) through an acceptance of source kind {reg['request']['acceptance_kind']}.", '',
     '---', '', '## Current Exceptions', '',
     'Every exception in force, from every register. An exception that is recorded but not active, such as one waiting on the AO, is listed under its register below.', '',
     '| Register | Exception | Owner | Approved by | Approved | Ends | Renewals |', '|---|---|---|---|---|---|---|']
for e in sorted((e for e in items if e['active']), key=lambda e: (str(e['ends']), e['register'])):
    L.append(f"| {e['title']} | {cell(e['id'])} | {cell(e['owner'])} | {cell(e['approver'])} | {cell(e['approved'])} | {cell(e['ends'])} | {e['renewals']} |")
L += ['', '---', '', '## Registers', '',
      'Each tool register stays where its tool reads it. The outcome named beside it sets its own rules, and this page holds it to the common ones too.', '',
      '| Register | Outcome | File | Active | Inactive | Own term limit |', '|---|---|---|---|---|---|']
for r in reg['registers']:
    mine = [e for e in items if e['register'] == r['id']]
    act = sum(1 for e in mine if e['active'])
    L.append(f"| {r['title']} | {r['outcome']} | [`{r['file']}`]({BLOB}{r['file']}) | {act} | {len(mine) - act} | {str(r['max_days']) + ' days' if r.get('max_days') else 'None'} |")
pol = [e for e in items if e['register'] == 'policy']
L.append(f"| Policy exceptions | GV-2.2 | [`tools/exceptions/register.yaml`]({BLOB}tools/exceptions/register.yaml) | {sum(1 for e in pol if e['active'])} | {sum(1 for e in pol if not e['active'])} | None |")
L += ['', '---', '', '## Not Exceptions', '',
      'These lists look like exception registers but hold something else, so the common rules do not apply to them.', '',
      '| File | Key | Why it is not an exception |', '|---|---|---|']
L += [f"| `{x['file']}` | `{x['path']}` | {x['why']} |" for x in reg['not_exceptions']]
L.append('')
page = '\n'.join(L)

if '--check' in sys.argv:
    have = open(OUT, encoding='utf-8').read().replace('\r\n', '\n') if os.path.exists(OUT) else ''
    if have != page:
        sys.exit('Policy-Exception-Register.md is out of date. Run python tools/exceptions/wiki.py')
    print('the policy exception register page matches its registers')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
