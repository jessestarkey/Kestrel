"""Write the Policy Exception Register page from every register register.yaml indexes. GV-2.2.2 and GV-2.2.3.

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
import trends as T  # noqa: E402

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
     '*Traces to GV-2.2.1, GV-2.2.2, and GV-2.2.3.*', '',
     f"**How it is kept.** This page is generated from [`register.yaml`]({BLOB}tools/exceptions/register.yaml) and the registers it indexes. A [check]({BLOB}tools/exceptions/check.py) in the Validate infrastructure workflow fails when an exception passes its end date, runs longer than {reg['max_days'] // 365} year from its approval, or lacks its owner, approver, or compensating measures. It reports each exception that ends within {reg['notice_days']} days, so the owner can remediate, re-justify, or escalate it in time. It also fails when an exception-shaped list appears anywhere in the repository outside this index.", '',
     '---', '', '## Requesting an Exception', '',
     f"Every exception starts as a {reg['request']['request_type']} request in the {reg['request']['service_desk']}. It records these fields: {', '.join(reg['request']['fields'])}. A request missing its {' or its '.join(f.lower() for f in reg['request']['refuse_without'])} is refused. The {reg['request']['scored_by']} scores the risk, and approval follows Risk Acceptance Process (`RK-1.4`) through an acceptance of source kind {reg['request']['acceptance_kind']}.", '',
     '---', '', '## Current Exceptions', '',
     'Every exception in force, from every register. An exception that is recorded but not active, such as one waiting on the AO, is listed under its register below.', '',
     '| Register | Exception | Owner | Approved by | Approved | Ends | Renewals |', '|---|---|---|---|---|---|---|']
for e in sorted((e for e in items if e['active']), key=lambda e: (str(e['ends']), e['register'])):
    L.append(f"| {e['title']} | {cell(e['id'])} | {cell(e['owner'])} | {cell(e['approver'])} | {cell(e['approved'])} | {cell(e['ends'])} | {e['renewals']} |")
# GV-2.2.3. The trend groupings carry dates rather than ages, so the page changes only
# when a register does. trends.py adds the ages for each quarter's report.
tr = reg['trend_reporting']
grouped = T.groups([e for e in items if e['active']], T.claims())
L += ['', '---', '', '## Trends', '',
      f"The ISSM reports the exception population to the {tr['to'].lower()} every {tr['cadence_months']} months, from {tr['first_due']}, and the report feeds the {tr['feeds']}. "
      f"The report groups exceptions by the requirement they depart from, not by who asked, since repeated exceptions to one requirement point at the requirement. "
      f"A requirement or control family holding {tr['signal']} exceptions, or an exception renewed {tr['signal']} times, is a design signal the committee sends to the requirement's owner. "
      f"The groupings below cover the exceptions in force, and [`trends.py`]({BLOB}tools/exceptions/trends.py) adds each one's age and renewal count for the quarter's report.", '']
for kind, head in (('requirement', 'Requirement'), ('family', 'Control family'), ('owner', 'Owner')):
    L += [f'| {head} | Exceptions | Most renewals | Earliest approved |', '|---|---|---|---|']
    L += [f"| {cell(k)} | {v['count']} | {v['renewals']} | {v['earliest']} |" for k, v in grouped[kind].items()] or ['| None | 0 | 0 | None |']
    L.append('')
sig = T.signals(grouped, [e for e in items if e['active']], tr['signal'])
L.append(f"**Design signals in force:** {'; '.join(sig) + '.' if sig else 'None.'}")
L += ['', '**Reports filed:**', '']
reps = reg.get('trend_reports') or []
if reps:
    L += ['| Quarter | Date | Delivered to | Active | Recorded | Signals |', '|---|---|---|---|---|---|']
    L += [f"| {r['quarter']} | {r['date']} | {', '.join(r['delivered_to'])} | {r['counts']['active']} | {r['counts']['recorded']} | {'; '.join(r.get('signals') or []) or 'None'} |" for r in reps]
else:
    L.append(f"None yet. The first falls due {tr['first_due']}.")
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
