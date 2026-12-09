"""Write the AI/ML Governance Charter's inventory table from use-cases.yaml. GV-4.1.1.

The table sits in the charter's Section 1, between its markers, and lists every use case
that is not retired, with its tier and the date its reassessment falls due.

Run from the repository root: python tools/ai/build.py
With --check, it fails if the committed table differs from what it would write.
"""
import datetime, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md')
START, END = '<!-- ai-use-cases:start -->', '<!-- ai-use-cases:end -->'
REVIEW_DAYS = {'High': 182, 'Moderate': 365, 'Low': 365}
reg = yaml.safe_load(open(os.path.join(HERE, 'use-cases.yaml'), encoding='utf-8'))


def due(u):
    assessed = datetime.date.fromisoformat(str(u['assessed']))
    return (assessed + datetime.timedelta(days=REVIEW_DAYS[u['tier']])).isoformat()


rows = ['| Use case | Sponsor | Models | Can act | Tier | Status | Reassess by |', '|---|---|---|---|---|---|---|']
for u in reg['use_cases']:
    if u['status'] != 'retired':
        models = ', '.join(reg['models'][m][0].lower() + reg['models'][m][1:] if i else reg['models'][m] for i, m in enumerate(u['models']))
        rows.append(f"| {u['id']}: {u['name']} | {u['sponsor']} | {models} | {u['can_act']} | {u['tier']} | {u['status'].capitalize()} | {due(u)} |")
charter = open(CHARTER, encoding='utf-8').read()
new = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda _: START + '\n' + '\n'.join(rows) + '\n' + END, charter, flags=re.S)

if '--check' in sys.argv:
    if START not in charter or new != charter:
        sys.exit('The charter\'s inventory table is out of date with use-cases.yaml, run python tools/ai/build.py')
    print('The charter\'s inventory table matches use-cases.yaml')
else:
    open(CHARTER, 'w', encoding='utf-8', newline='\n').write(new)
    print(f'Wrote {len(rows) - 2} use cases to the charter\'s inventory table')
