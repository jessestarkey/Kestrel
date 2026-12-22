"""Write the item table on the Plan of Action and Milestones wiki page from poam.yaml. RK-1.8 and RK-1.3.4.

The procedure on the page is written by hand. Only the part between the items markers is
generated, so the page and the register cannot disagree. Once the register holds an
item, the OSCAL POA&M must also be built for the authorization package, since OSCAL
requires at least one item.

Run from the repository root: python tools/poam/wiki.py
With --check, it fails if the committed page differs from what it would write, or if
the register holds an item and the OSCAL POA&M has not been built.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Plan-of-Action-and-Milestones.md')
OSCAL = os.path.join(ROOT, 'docs', '07-poam', 'kestrel-poam.oscal.json')
START, END = '<!-- items:start -->', '<!-- items:end -->'
items = yaml.safe_load(open(os.path.join(HERE, 'poam.yaml'), encoding='utf-8')).get('items') or []
# RK-1.3.4. Each item's risk register entry, from the link the register holds.
sys.path.insert(0, os.path.join(ROOT, 'tools', 'risk'))
from links import risks_of_items  # noqa: E402
risk_of = risks_of_items(yaml.safe_load(open(os.path.join(ROOT, 'tools', 'risk', 'register.yaml'), encoding='utf-8')))

if items:
    rows = ['| Item | Weakness | Source | Controls | Severity | Owner | Next milestone | Scheduled completion | Status | Risk register entry |', '|---|---|---|---|---|---|---|---|---|---|']
    for i in items:
        nxt = next((m for m in i['milestones'] if not m.get('done')), None)
        rows.append(f"| {i['id']} | {i['weakness']} | {i['source']['kind']}, {i['source']['ref']} | {', '.join(i['controls'])} | {i['severity']} | {i['owner']} | "
                    f"{nxt['action'] + ', ' + str(nxt['due']) if nxt else 'None'} | {i['scheduled_completion']} | {i['status']} | {', '.join(risk_of.get(i['id'], [])) or 'None'} |")
    table = '\n'.join(rows)
else:
    table = 'No items are open or closed. The first comes from the first finding KESTREL will fix rather than accept.'

page = open(PAGE, encoding='utf-8').read()
new = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: f'{START}\n{table}\n{END}', page, flags=re.S)
if '--check' in sys.argv:
    errors = []
    if new != page:
        errors.append('The page\'s item table differs from poam.yaml. Run python tools/poam/wiki.py.')
    if items and not os.path.exists(OSCAL):
        errors.append('The register holds an item, so the OSCAL POA&M must be built and validated for the authorization package.')
    if errors:
        sys.exit('\n'.join(errors))
    print(f'The page lists the register\'s {len(items)} items')
else:
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(new)
    print(f'Wrote {len(items)} items to the page')
