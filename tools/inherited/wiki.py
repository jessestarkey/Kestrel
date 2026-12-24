"""Write the Provider Authorization Register wiki page from providers.yaml. GV-5.12.

Run from the repository root: python tools/inherited/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'sctm'))
from dispositions import INHERITED  # noqa: E402

OUT = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Provider-Authorization-Register.md')
SRC = 'https://github.com/jessestarkey/Kestrel/blob/main/tools/inherited'
reg = yaml.safe_load(open(os.path.join(HERE, 'providers.yaml'), encoding='utf-8'))

cited = {}
for control, (provs, _) in INHERITED.items():
    for p in provs:
        cited.setdefault(p, []).append(control)

L = ['> **Notional system.** KESTREL is fictional. This page stands in for the provider authorization register in KESTREL\'s self-hosted Confluence. Its authorizations, dates, and decisions are invented to show what a live register holds.', '',
     '# KESTREL Provider Authorization Register', '',
     'This register records every provider KESTREL inherits a control from, the authorization that makes the inheritance valid, and when the ISSM last confirmed it. It also tracks what KESTREL\'s design needs a provider to confirm beyond its authorization.', '',
     '**NIST Control Mapping:** SA-9 (partial), CA-6(2) (partial), held through GV-5.12.', '',
     '*Traces to GV-5.12.1 to GV-5.12.4.*', '',
     f'**How it is kept.** The register is generated from [`providers.yaml`]({SRC}/providers.yaml). A [check]({SRC}/check.py) in the Validate infrastructure workflow confirms four things. Every provider the SCTM cites is here, and every authorization is current and verified within the last quarter. Every cloud service and service provider has its customer responsibility matrix integrated into the SCTM, and every open item has an owner and a date it is needed by. An item past that date must record a follow-up within the next quarter, what KESTREL does meanwhile, and a fallback if the provider says no. The ISSM re-verifies each provider every quarter, through a recurring issue on the board.', '',
     '---', '', '## Providers', '',
     '| Provider | Authorization | Granted | Expires | Last verified | Responsibility matrix | Controls inherited |',
     '|---|---|---|---|---|---|---|']
for pid, p in reg['providers'].items():
    crm = p.get('crm')
    crm_s = f"Version {crm['version']}, integrated {crm['integrated']}" if crm else 'Not applicable'
    ctl = ', '.join(sorted(cited.get(pid, []))) or 'None yet'
    # A renewal keeps the first grant date and shows the renewal beside it.
    granted = f"{p['granted']}, renewed {p['renewed']}" if p.get('renewed') else p.get('granted', 'Not applicable')
    L.append(f"| {p['name'][0].upper() + p['name'][1:]} | {p['authorization']} | {granted} | "
             f"{p.get('expires', 'Not applicable' if p['kind'] == 'policy' else 'Continuous monitoring')} | {p['last_verified']} | {crm_s} | {ctl} |")
L += ['', '## Items Providers Must Confirm', '',
      '| Item | Provider | What KESTREL needs | Blocks | Status | Result or owner |', '|---|---|---|---|---|---|']
for i in sorted(reg['open_items'], key=lambda x: (x['status'] != 'open', x['id'])):
    who = i['result'] if i['status'] == 'confirmed' else f"{i['owner']}, needed by {i['needed_by']}"
    status = f"Confirmed {i['resolved']}" if i['status'] == 'confirmed' else i['status'].capitalize()
    if i.get('follow_up'):
        status = 'Overdue'
        who += f". Chased {i['chased']}, follow-up {i['follow_up']}. Meanwhile: {i['interim']} Fallback: {i['fallback']}"
    L.append(f"| `{i['id']}` | {reg['providers'][i['provider']]['name']} | {i['need']} | {i['blocks']} | {status} | {who} |")
L += ['', '## Reciprocity and Joint Authorization Terms', '',
      'Each authority below either issues an authorization the government AO accepts in place of assessing that part again (reciprocity), or shares authority over part of KESTREL with the government AO (joint). '
      'The terms record what each side accepts, the conditions each imposes, and how a change one side approves reaches the other. '
      'They were recorded before the first change tested them, and they are revisited whenever an agreement or an authorization changes. '
      'KESTREL holds no SCI or SAP data, so no pair of intelligence and special access authorities applies.', '',
      '| Authority | Kind | Instrument | KESTREL accepts | They accept | Conditions | A change reaches them | A change reaches KESTREL | Notice | Recorded |',
      '|---|---|---|---|---|---|---|---|---|---|']
for r in reg.get('reciprocity', []):
    cond = '<br>'.join([f"Government AO: {c.rstrip('.')}." for c in r['conditions']['kestrel_ao']] + [f"Other authority: {c.rstrip('.')}." for c in r['conditions']['other']])
    notice = f"{r['notice_days']} days" if r['notice_days'] else 'None'
    L.append(f"| {r['authority']} | {r['kind'].capitalize()} | {r['instrument']} | {r['kestrel_accepts']} | {r['they_accept']} | {cond} | "
             f"{r['change_path']['to_them']} | {r['change_path']['from_them']} | {notice} | {r['recorded']} |")
L += ['', '## Evidence', '']
for pid, p in reg['providers'].items():
    L.append(f"- **{p['name'][0].upper() + p['name'][1:]}:** {p['evidence']}.")
page = '\n'.join(L) + '\n'

if '--check' in sys.argv:
    current = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if current.replace('\r\n', '\n') != page:
        sys.exit('Provider-Authorization-Register.md is out of date. Run python tools/inherited/wiki.py')
    print('the register page matches providers.yaml')
else:
    open(OUT, 'w', encoding='utf-8', newline='\n').write(page)
    print(f'wrote {os.path.relpath(OUT, ROOT)}')
