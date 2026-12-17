"""Write the Privacy Impact Assessment page's tables from pia.yaml. CO-4.2.1 to CO-4.2.4.

The page is written by hand. Only the parts between its markers are generated, so the
assessment the check reads and the page cannot differ. Each Privacy Act statement is
built from the collection it covers, so it gives the same authority, purpose, and
routine uses the assessment does. The page keeps its own line endings.

Run from the repository root: python tools/privacy/wiki.py [pia.yaml [page.md]]
With --check, it fails if the page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
args = [a for a in sys.argv[1:] if a != '--check'] + [None, None]
pia = yaml.safe_load(open(args[0] or os.path.join(HERE, 'pia.yaml'), encoding='utf-8'))
PAGE = args[1] or os.path.join(ROOT, 'tools', 'github', 'wiki', 'Privacy-Impact-Assessment.md')
dmp = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'dmp', 'dmp.yaml'), encoding='utf-8'))


def retention(c):
    row = next(r for r in dmp['retention'] if r['row'] == c['dmp']['row'])
    return next(k['retain'] for k in row['classes'] if k['what'] == c['dmp']['what'])


def statement(n):
    """A notice's text: a Privacy Act statement with the four 552a(e)(3) elements, or a notice."""
    cols = [c for c in pia['collections'] if n['id'] in c['notice_at']]
    if not n['privacy_act_statement']:
        return f"Notice, not a Privacy Act statement. Purpose: {'; '.join(c['purpose'] for c in cols)}."
    law = ', '.join(pia['authority'][:-1]) + f", and {pia['authority'][-1]}" if len(pia['authority']) > 1 else pia['authority'][0]
    return (f"**Authority:** {law}. **Principal purpose:** {' '.join(c['purpose'] + '.' for c in cols)} "
            f"**Routine uses:** {pia['routine_uses']}. **Disclosure:** {n['disclosure']}.")


blocks = {
    'triggers': ['| Criterion | When it applies |', '|---|---|'] + [f"| `{t['id']}` | {t['text']} |" for t in pia['triggers']],
    'intake': ['| Intake path | Process | How it is wired |', '|---|---|---|'] +
              [f"| `{p['id']}` | {p['process']} | {p['wired']} |" for p in pia['intake']['paths']],
    'authority': [f'- {a}' for a in pia['authority']],
    'collections': ['| Collection | CCSD row | Elements | Sources | Purpose | Retrieved by identifier | System of records notice | Shared with | Kept for, per the DMP |',
                    '|---|---|---|---|---|---|---|---|---|'] +
                   [f"| {c['name']} | {c['ccsd_row']} | {', '.join(c['elements'])} | {', '.join(c['sources'])} | {c['purpose']} | "
                    f"{'Yes' if c['retrieved_by_identifier'] else 'No'} | {c['sorn']} | {', '.join(c['shared_with'])} | {retention(c)} |"
                    for c in pia['collections']],
    'risks': ['| Risk | Collection | Mitigation |', '|---|---|---|'] +
             [f"| {r['risk']} | {next(c['name'] for c in pia['collections'] if c['id'] == r['collection'])} | {r['mitigation']} |"
              for r in pia['risks']],
    'reassessment': ['| SIA record | Change | Decision | Result |', '|---|---|---|---|'] +
                    [f"| [{s['record']}]({next((f[:-3] for f in sorted(os.listdir(os.path.join(ROOT, 'tools', 'github', 'wiki'))) if f.startswith(s['record'])), s['record'])}) "
                     f"| {s['change']} | {s['decision'].capitalize()} | {s['result']} |" for s in pia['reassessment']['screenings']],
    'notices': ['| Point of collection | Collections | Notice |', '|---|---|---|'] +
               [f"| {n['where']} | {', '.join(c['name'] for c in pia['collections'] if n['id'] in c['notice_at'])} | {statement(n)} |"
                for n in pia['notices']],
}

raw = open(PAGE, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in raw else '\n'
new = raw
for name, rows in blocks.items():
    start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
    if start not in raw:
        sys.exit(f'The assessment page has no {start} marker')
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: start + nl + nl.join(rows) + nl + end, new, flags=re.S)
summary = (f"{len(pia['triggers'])} trigger criteria, {len(pia['collections'])} collections, {len(pia['risks'])} risks, "
           f"{len(pia['notices'])} notices, and {len(pia['reassessment']['screenings'])} screenings")
if '--check' in sys.argv:
    if new != raw:
        sys.exit('The Privacy Impact Assessment page differs from pia.yaml. Run python tools/privacy/wiki.py.')
    print(f'The Privacy Impact Assessment page shows {summary}')
else:
    open(PAGE, 'w', encoding='utf-8', newline='').write(new)
    print(f'Wrote {summary} to the Privacy Impact Assessment page')
