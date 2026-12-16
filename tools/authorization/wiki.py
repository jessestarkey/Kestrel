"""Write the trigger table on the Ongoing Authorization wiki page from triggers.yaml. GV-5.10.2.

The procedure on the page is written by hand. Only the part between the triggers
markers is generated, so the page engineers read and the criteria the AO agreed cannot
disagree.

Run from the repository root: python tools/authorization/wiki.py
With --check, it fails if the committed page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PAGE = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Ongoing-Authorization.md')
START, END = '<!-- triggers:start -->', '<!-- triggers:end -->'
reg = yaml.safe_load(open(os.path.join(HERE, 'triggers.yaml'), encoding='utf-8'))

rows = []
for r in reg['responses']:
    rows += ['', f'**{r}**', '', '| Trigger | Kind | How it is detected | Due | Flagged by the intake |', '|---|---|---|---|---|']
    for c in reg['criteria']:
        if c['response'] == r:
            rows.append(f"| {c['text']} | {c['kind'].capitalize()} | {c['detected_by']} | {c.get('due', 'Not applicable')} | {'Yes' if c['intake'] else 'No'} |")
table = '\n'.join(rows[1:])

page = open(PAGE, encoding='utf-8').read()
new = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: f'{START}\n{table}\n{END}', page, flags=re.S)
if '--check' in sys.argv:
    if new != page:
        sys.exit('The Ongoing Authorization page\'s trigger table differs from triggers.yaml. Run python tools/authorization/wiki.py.')
    print(f"The page lists the {len(reg['criteria'])} agreed triggers")
else:
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(new)
    print(f"Wrote {len(reg['criteria'])} triggers to the page")
