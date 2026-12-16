"""Write the tier and ladder tables in the Risk Management Program Charter from appetite.yaml. RK-1.2.

The charter is written by hand. Only the parts between the tiers and ladder markers are
generated, so the statement the AO approved and the tables acceptors read cannot differ.

Run from the repository root: python tools/risk/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Risk-Management-Program-Charter.md')
rec = yaml.safe_load(open(os.path.join(HERE, 'appetite.yaml'), encoding='utf-8'))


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

page = open(PAGE, encoding='utf-8').read()
new = page
for name, table in (('tiers', tiers), ('ladder', ladder)):
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + '\n' + '\n'.join(table) + '\n' + end, new, flags=re.S)
if '--check' in sys.argv:
    if new != page:
        sys.exit('The charter\'s tier or ladder table differs from appetite.yaml. Run python tools/risk/wiki.py.')
    print(f"The charter shows the statement's {len(rec['tiers'])} tiers and {len(rec['ladder'])} ladder rows")
else:
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(new)
    print(f"Wrote {len(rec['tiers'])} tiers and {len(rec['ladder'])} ladder rows to the charter")
