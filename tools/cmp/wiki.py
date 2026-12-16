"""Write the CMP's configuration item and baseline tables from baselines.yaml. DI-6.1.1.

The CMP is written by hand. Only the parts between the ci-classes and baselines markers
are generated, so the plan and the register the checks read cannot differ.

Run from the repository root: python tools/cmp/wiki.py [baselines.yaml [cmp.md]]
With --check, it fails if the page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if a != '--check'] + [None, None]
reg = yaml.safe_load(open(args[0] or os.path.join(HERE, 'baselines.yaml'), encoding='utf-8'))
PAGE = args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md')
REPO = 'https://github.com/jessestarkey/Kestrel/blob/main/'
classes = reg.get('classes') or []
baselines = reg.get('baselines') or []
names = {c['id']: c['name'] for c in classes}

ci = ['| Class | What it holds | How an item is identified | Authoritative copy |', '|---|---|---|---|']
ci += [f"| {c['name']} | {c['examples']} | {c['identified_by']} | {c['authoritative']} |" for c in classes]

bl = ['| Baseline | Class | Owner | Held in | Checked by | CMP section | Status |', '|---|---|---|---|---|---|---|']
for c in classes:
    for b in (x for x in baselines if x.get('class') == c['id']):
        held = ', '.join(f'[`{p}`]({REPO}{p})' for p in b.get('held_in') or []) or 'Not yet built'
        check = f"`{b['checked_by']}`" if b.get('checked_by') else 'None yet'
        status = 'Built' if b.get('status') == 'built' else f"Pending, from {b.get('from')}"
        bl.append(f"| {b['name']} | {names[c['id']]} | {b['owner']} | {held} | {check} | {b['cmp_section']} | {status} |")

page = open(PAGE, encoding='utf-8').read()
new = page
for name, table in (('ci-classes', ci), ('baselines', bl)):
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    if start not in page:
        sys.exit(f'The CMP has no {start} marker')
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + '\n' + '\n'.join(table) + '\n' + end, new, flags=re.S)
if '--check' in sys.argv:
    if new != page:
        sys.exit('The CMP\'s configuration item or baseline table differs from baselines.yaml. Run python tools/cmp/wiki.py.')
    print(f'The CMP shows {len(classes)} configuration item classes and {len(baselines)} baselines')
else:
    open(PAGE, 'w', encoding='utf-8', newline='\n').write(new)
    print(f'Wrote {len(classes)} configuration item classes and {len(baselines)} baselines to the CMP')
