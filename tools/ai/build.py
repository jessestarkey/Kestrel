"""Write the AI/ML Governance Charter's generated tables. GV-4.1.1, GV-4.4.1, and GV-4.4.4.

The inventory table sits in the charter's Section 1 and lists every use case that is not
retired, with its tier and the date its reassessment falls due, from use-cases.yaml. The
roster table sits in Section 4 and lists the board's standing members, from board.yaml.
The posture tables sit in Section 8, from posture.py, which draws on every register.

Run from the repository root: python tools/ai/build.py
With --check, it fails if a committed table differs from what it would write.
"""
import datetime, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md')
MARKERS = {'inventory': ('<!-- ai-use-cases:start -->', '<!-- ai-use-cases:end -->'),
           'roster': ('<!-- ai-board:start -->', '<!-- ai-board:end -->'),
           'posture-measures': ('<!-- ai-posture-measures:start -->', '<!-- ai-posture-measures:end -->'),
           'posture-models': ('<!-- ai-posture-models:start -->', '<!-- ai-posture-models:end -->')}
REVIEW_DAYS = {'High': 182, 'Moderate': 365, 'Low': 365}
reg = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))
board = yaml.safe_load(open(os.path.join(HERE, 'board.yaml'), encoding='utf-8'))


def due(u):
    assessed = datetime.date.fromisoformat(str(u['assessed']))
    return (assessed + datetime.timedelta(days=REVIEW_DAYS[u['tier']])).isoformat()


def lower_first(text):
    return text[0].lower() + text[1:]


tables = {'inventory': ['| Use case | Sponsor | Models | Can act | Tier | Status | Reassess by |', '|---|---|---|---|---|---|---|'],
          'roster': ['| Position | Holder | Joins |', '|---|---|---|']}
for u in reg['use_cases']:
    if u['status'] != 'retired':
        models = ', '.join(reg['models'][m] if i == 0 else lower_first(reg['models'][m]) for i, m in enumerate(u['models']))
        tables['inventory'].append(f"| {u['id']}: {u['name']} | {u['sponsor']} | {models} | {u['can_act']} | {u['tier']} | {u['status'].capitalize()} | {due(u)} |")
for m in board['members']:
    tables['roster'].append(f"| {m['title']} | {m['holder']} | {m.get('joins', 'every review').capitalize()} |")

sys.path.insert(0, HERE)
import posture  # noqa: E402
tables.update(posture.tables())

charter = open(CHARTER, encoding='utf-8').read()
new = charter
for key, (start, end) in MARKERS.items():
    body = start + '\n' + '\n'.join(tables[key]) + '\n' + end
    new = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: body, new, flags=re.S)

if '--check' in sys.argv:
    if any(start not in charter for start, _ in MARKERS.values()) or new != charter:
        sys.exit('The charter\'s generated tables are out of date with their registers, run python tools/ai/build.py')
    print('The charter\'s inventory, roster, and posture tables match their registers')
else:
    open(CHARTER, 'w', encoding='utf-8', newline='\n').write(new)
    print(f"Wrote {len(tables['inventory']) - 2} use cases and {len(tables['roster']) - 2} board members to the charter")
