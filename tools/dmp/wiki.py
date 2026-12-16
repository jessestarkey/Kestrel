"""Write the DMP's retention and minimization tables from dmp.yaml. DA-1.9.2 and DA-1.9.3.

The DMP is written by hand. Only the parts between the retention and minimization markers
are generated, so the plan and the schedule the check reads cannot differ. The page keeps
its own line endings.

Run from the repository root: python tools/dmp/wiki.py [dmp.yaml [dmp.md]]
With --check, it fails if the page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if a != '--check'] + [None, None]
data = yaml.safe_load(open(args[0] or os.path.join(HERE, 'dmp.yaml'), encoding='utf-8'))
PAGE = args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md')
methods = {m['id']: m['name'] for m in data['methods']}


def authority(s):
    if s['kind'] == 'grs':
        return f"{s['item']}, {s['daa']}"
    if s['kind'] == 'component':
        return f"{s['item']} (Notional, pending the records officer)"
    if s['kind'] == 'plan':
        return s['plan']
    return f"Not a record: {s['why'][0].lower()}{s['why'][1:]}"


ret = ['| Row | Data | Record class | Kept for | Disposition | Governing schedule | Approved by |', '|---|---|---|---|---|---|---|']
for e in data['retention']:
    for i, c in enumerate(e['classes']):
        head = f"| {e['row']} | {e['name']} |" if i == 0 else '| | |'
        who = ', '.join(e['approved_by']) if i == 0 else ''
        ret.append(f"{head} {c['what']} | {c['retain']} | {methods[c['method']]} | {authority(c['source'])} | {who} |")

dis = ['| Method | What it does | NIST SP 800-88 Rev. 2 method |', '|---|---|---|']
dis += [f"| {m['name']} | {m['text']} | {m['sp800_88'].capitalize() if m['sp800_88'] != 'none' else 'None, no media is sanitized'} |" for m in data['methods']]

mini = ['| Purpose | CCSD rows | Collected | Kept | Approved by |', '|---|---|---|---|---|']
mini += [f"| {r['purpose']} | {', '.join(str(n) for n in r['rows'])} | {r['collect']} | {r['keep']} | {r['approved_by']} |" for r in data['minimization']]

raw = open(PAGE, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
new = raw
for name, rows in (('retention', ret), ('disposition', dis), ('minimization', mini)):
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    if start not in raw:
        sys.exit(f'The DMP has no {start} marker')
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + nl + nl.join(rows) + nl + end, new, flags=re.S)
if '--check' in sys.argv:
    if new != raw:
        sys.exit('The DMP\'s retention or minimization tables differ from dmp.yaml. Run python tools/dmp/wiki.py.')
    print(f"The DMP shows {len(data['retention'])} information types, {len(data['methods'])} disposition methods, and {len(data['minimization'])} minimization rules")
else:
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print(f"Wrote {len(data['retention'])} information types, {len(data['methods'])} disposition methods, and {len(data['minimization'])} minimization rules to the DMP")
