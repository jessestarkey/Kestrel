"""Write the ASP's requirement tables from requirements.yaml. AP-1.3.1 and AP-1.3.2.

The ASP is written by hand. Only the parts between the requirements and requirement-trace
markers are generated, so the plan and the set the check reads cannot differ. The page
keeps its own line endings.

Run from the repository root: python tools/requirements/wiki.py [requirements.yaml [asp.md]]
With --check, it fails if the page differs from what it would write.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reqs as R  # noqa: E402

args = [a for a in sys.argv[1:] if a != '--check'] + [None, None]
data = R.load(args[0])
PAGE = args[1] or os.path.join(R.ROOT, 'tools', 'github', 'wiki', 'Application-Security-Plan.md')
active = R.active(data)

table = ['| ID | Area | Requirement | How it is tested | ASVS 5.0 | Controls |', '|---|---|---|---|---|---|']
for r in active:
    asvs = ', '.join(r['asvs']) + (', Level 3 only' if r.get('level') == 3 else '')
    table.append(f"| {r['id']} | {r['area']} | {r['statement']} | {r['test']} | {asvs} | {', '.join(r['controls'])} |")

trace = ['| Control | Why an application implements it | Requirements |', '|---|---|---|']
for a in data['allocation']:
    ids = [r['id'] for r in active if a['control'] in r['controls']]
    trace.append(f"| {a['control']} | {a['why']} | {', '.join(ids) or 'None'} |")

raw = open(PAGE, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
new = raw
for name, rows in (('requirements', table), ('requirement-trace', trace)):
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    if start not in raw:
        sys.exit(f'The ASP has no {start} marker')
    block = start + nl + nl.join(rows) + nl + end
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: block, new, flags=re.S)
if '--check' in sys.argv:
    if new != raw:
        sys.exit('The ASP\'s requirement tables differ from requirements.yaml. Run python tools/requirements/wiki.py.')
    print(f'The ASP shows {len(active)} requirements and the trace of {len(data["allocation"])} allocated controls')
else:
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print(f'Wrote {len(active)} requirements and {len(data["allocation"])} allocated controls to the ASP')
