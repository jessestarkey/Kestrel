"""Write the privacy tables in the AISP and the DMP. AI-1.2.1, AI-1.2.2, and DA-1.7.1.

Both plans are written by hand. Only the parts between these markers are generated, so
the plans and the files the checks read cannot differ:
  AISP Section 1   privacy-requirements and privacy-techniques, from requirements.yaml
  DMP Section 4    release-tiers, from release.yaml
Each page keeps its own line endings.

Run from the repository root: python tools/privacy/plans.py
With --check, it fails if either page differs from what it would write.
"""
import os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIKI = os.path.join(ROOT, 'tools', 'github', 'wiki')
req = yaml.safe_load(open(os.path.join(HERE, 'requirements.yaml'), encoding='utf-8'))
rel = yaml.safe_load(open(os.path.join(HERE, 'release.yaml'), encoding='utf-8'))
cats = {c['id']: c for c in req['categories']}
NAMES = {'none': 'None', 'removal-masking': 'Removal and masking', 'generalization': 'Generalization',
         'differential-privacy': 'Differential privacy', 'blurring-cropping': 'Blurring or cropping people'}


def requirements():
    return '\n'.join(f"{r['id'][3:]}. {r['text']} *(Verified under `{r['verified_by']}`.)*" for r in req['requirements'])


def techniques():
    rows = ['| Data | CCSD rows | Use cases | Personal | Technique | Parameters | Utility floor |', '|---|---|---|---|---|---|---|']
    for c in req['categories']:
        kept = f"None, kept under requirement {c['retained_under'][3:]}" if c.get('retained_under') else NAMES[c['technique']]
        rows.append(f"| {c['name']} | {', '.join(map(str, c['ccsd_rows']))} | {', '.join(c['use_cases'])} | {'Yes' if c['personal'] else 'No'} | "
                    f"{kept} | {c.get('parameters') or 'Not applicable'} | {c.get('utility_floor') or 'Not applicable'} |")
    return '\n'.join(rows)


def tiers():
    rows = ['| CCSD row | Released as a dataset | Data | Technique | Parameters | Utility floor |', '|---|---|---|---|---|---|']
    for t in sorted(rel['tiers'], key=lambda t: t['row']):
        if not t['releasable']:
            rows.append(f"| {t['row']} | No | All | Not released. {t['reason']} | Not applicable | Not applicable |")
            continue
        for x in t['techniques']:
            c = cats.get(x.get('as_category'))
            if c:
                rows.append(f"| {t['row']} | Yes | {x['applies_to']} | {NAMES[c['technique']]}, as the AISP sets for {c['name'][0].lower() + c['name'][1:]} | "
                            f"{c['parameters']} | {c['utility_floor']} |")
            else:
                rows.append(f"| {t['row']} | Yes | {x['applies_to']} | {NAMES[x['technique']]} | {x['parameters']} | {x['utility_floor']} |")
    return '\n'.join(rows)


def fill(page, blocks):
    path = os.path.join(WIKI, page)
    old = open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in old else '\n'
    new = old
    for name, body in blocks.items():
        start, end = f'<!-- {name}:start -->', f'<!-- {name}:end -->'
        if start not in new:
            sys.exit(f'{page} has no {name} markers')
        new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: nl.join([start, body.replace('\n', nl), end]), new, flags=re.S)
    return path, old, new


pages = [fill('AI-ML-Security-Plan.md', {'privacy-requirements': requirements(), 'privacy-techniques': techniques()}),
         fill('Data-Management-Plan.md', {'release-tiers': tiers()})]
if '--check' in sys.argv:
    stale = [os.path.basename(p) for p, old, new in pages if old != new]
    if stale:
        sys.exit(f"{', '.join(stale)} differ from the privacy files. Run python tools/privacy/plans.py.")
    print('The AISP and the DMP match the privacy requirements and the release tiers')
else:
    for p, old, new in pages:
        open(p, 'w', encoding='utf-8', newline='').write(new)
    print('Wrote the AISP privacy tables and the DMP release table')
