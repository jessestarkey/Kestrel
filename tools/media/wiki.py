"""Write the Media Protection Procedures' tables from media.yaml. DA-1.8.1 to DA-1.8.3.

The page is written by hand. Only the parts between the media-marking, media-handling, and
media-sanitization markers are generated, so the procedure and the file the check reads cannot differ.

Run from the repository root: python tools/media/wiki.py [media.yaml [page.md]]
With --check, it fails if the page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if a != '--check'] + [None, None]
data = yaml.safe_load(open(args[0] or os.path.join(HERE, 'media.yaml'), encoding='utf-8'))
PAGE = args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Media-Protection-Procedures.md')
classes = data['classes']

mark = ['| Class | Holds | Marking | Identifier | Protection | From |', '|---|---|---|---|---|---|']
mark += [f"| {c['name']} | {c['holds']} | {c['marking']} | `{c['identifier'].split(', ')[0]}` | {c['encryption']} | {c['from_phase']} |" for c in classes]

hand = ['| Class | Issued by | Custodian | Accountability record | Transport | Storage | Read only at |', '|---|---|---|---|---|---|---|']
hand += [f"| {c['name']} | {c['issued_by']} | {c['custodian']} | {c['record']} | {c['transport']} | {c['storage']} | {', '.join(c['reads_at'])} |" for c in classes]

names = {m['id']: m['name'] for m in yaml.safe_load(open(os.path.join(ROOT, 'tools', 'dmp', 'dmp.yaml'), encoding='utf-8'))['methods']}


def steps(v):
    return ', then '.join(names[m] if i == 0 else names[m][0].lower() + names[m][1:] for i, m in enumerate(v)) if isinstance(v, list) else str(v)[0].upper() + str(v)[1:]


san = ['| Media | Data it held | Before reuse inside KESTREL | Before it leaves KESTREL | Performed by |', '|---|---|---|---|---|']
san += [f"| {s['name']} | {s['held']} | {steps(s['reuse'])} | {steps(s['leaves'])} | {s['performed_by']} |" for s in data['sanitization']['types']]

raw = open(PAGE, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
new = raw
for name, rows in (('media-marking', mark), ('media-handling', hand), ('media-sanitization', san)):
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    if start not in raw:
        sys.exit(f'The page has no {start} marker')
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + nl + nl.join(rows) + nl + end, new, flags=re.S)
if '--check' in sys.argv:
    if new != raw:
        sys.exit('The Media Protection Procedures\' tables differ from media.yaml. Run python tools/media/wiki.py.')
    print(f'The Media Protection Procedures show {len(classes)} permitted classes')
else:
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print(f'Wrote {len(classes)} permitted classes to the Media Protection Procedures')
