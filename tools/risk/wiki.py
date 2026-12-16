"""Write the charter's tier and ladder tables and the acceptance register table. RK-1.2 and RK-1.4.

The Risk Management Program Charter and the Risk Acceptance Process are written by hand.
Only the parts between their markers are generated, from appetite.yaml and
acceptances.yaml, so the statement the AO approved, the tables acceptors read, and the
register eMASS mirrors cannot differ.

Run from the repository root: python tools/risk/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md')
ACC_PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Acceptance-Process.md')
rec = yaml.safe_load(open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))
accs = yaml.safe_load(open(os.path.join(HERE, 'acceptances.yaml'), encoding='utf-8')).get('acceptances') or []


def band(v):
    return ' and '.join([', '.join(v[:-1]), v[-1]] if len(v) > 2 else v) if v else 'None'


def who(cell):
    if cell['by'] == 'Never carried':
        return 'Never carried'
    role = rec['roles'][cell['by']]
    text = role['title'] + (", under the AO's delegation" if role['authority'] == 'delegated' else '')
    return text + (f", {cell['limit']}" if cell.get('limit') else '')


tiers = ['| Tier | What it covers | Carried without further action | Treated, or accepted under the appendix\'s table | Never carried | Why |',
         '|---|---|---|---|---|---|']
tiers += [f"| {t['name']} | {t['covers']} | {band(t['carried'])} | {band(t['treated'])} | {band(t['never'])} | {t['why']} |" for t in rec['tiers']]
flight = next(t for t in rec['tiers'] if t['id'] == 'flight-safety-and-keys')
rows = ', '.join(str(r) for r in flight['ccsd_rows'][:-1]) + f", and {flight['ccsd_rows'][-1]}"
ladder = [f'| Residual risk | In CCSD rows {rows} | Elsewhere |', '|---|---|---|']
ladder += [f"| {r['rating']} | {who(r['flight-safety-and-keys'])} | {who(r['elsewhere'])} |" for r in rec['ladder']]

acc = ['| ID | Risk | Source | Owner | Rating | Decided by | Decided | Expires | Extensions | Last re-review | Status |',
       '|---|---|---|---|---|---|---|---|---|---|---|']
for a in accs:
    src = a['source']
    last = (a.get('reviews') or [{}])[-1]
    ext = a.get('extensions') or []
    by = rec['roles'].get(a.get('granted_by'), {}).get('title', a.get('granted_by') or 'Pending')
    acc.append(f"| {a['id']} | {a['risk']} | {src['kind']}, {src['ref']} | {a['owner']} | {a['rating']} ({a['likelihood']} x {a['impact']}) | "
               f"{by} | {a.get('decided') or 'Pending'} | {ext[-1]['expires'] if ext else a.get('expires') or 'None'} | {len(ext)} | "
               f"{(str(last['date']) + ', ' + last['decision']) if last else 'None yet'} | {a['status'].capitalize()} |")
if not accs:
    acc = ['No risk has been accepted.']

stale = []
for path, parts in ((PAGE, (('tiers', tiers), ('ladder', ladder))), (ACC_PAGE, (('acceptances', acc),))):
    page = open(path, encoding='utf-8').read()
    new = page
    for name, table in parts:
        start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
        new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + '\n' + '\n'.join(table) + '\n' + end, new, flags=re.S)
    if '--check' in sys.argv:
        if new != page:
            stale.append(os.path.basename(path))
    else:
        open(path, 'w', encoding='utf-8', newline='\n').write(new)
if '--check' in sys.argv:
    if stale:
        sys.exit(f"{', '.join(stale)} differs from appetite.yaml or acceptances.yaml. Run python tools/risk/wiki.py.")
    print(f"The charter shows the statement's {len(rec['tiers'])} tiers and {len(rec['ladder'])} ladder rows, "
          f"and the Risk Acceptance Process shows the register's {len(accs)} acceptances")
else:
    print(f"Wrote {len(rec['tiers'])} tiers and {len(rec['ladder'])} ladder rows to the charter, "
          f"and {len(accs)} acceptances to the Risk Acceptance Process")
