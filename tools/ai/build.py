"""Write the AI/ML Governance Charter's generated tables. GV-4.1.1, GV-4.2, GV-4.3, GV-4.4.1, GV-4.4.4, and GV-4.7.1.

The inventory table sits in the charter's Section 1 and lists every use case that is not
retired, with its tier and the date its reassessment falls due, from use-cases.yaml. The
shared asset and ranking tables sit in Section 2, from tools/threat-models/ai_assessment.py.
The policy table sits in Section 3, from principles.yaml. The roster table sits in Section
4 and lists the board's standing members, from board.yaml. The assistant table sits in
Section 7, from use-cases.yaml. The supplier tier and finding tables sit in Section 6,
from vendor-risk.yaml. The posture tables sit in Section 8, from posture.py, which draws
on every register.

Run from the repository root: python tools/ai/build.py
With --check, it fails if a committed table differs from what it would write.
"""
import datetime, os, re, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHARTER = os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Governance-Charter.md')
MARKERS = {'inventory': ('<!-- ai-use-cases:start -->', '<!-- ai-use-cases:end -->'),
           'ai-estate': ('<!-- ai-estate:start -->', '<!-- ai-estate:end -->'),
           'ai-ranking': ('<!-- ai-ranking:start -->', '<!-- ai-ranking:end -->'),
           'ai-principles': ('<!-- ai-principles:start -->', '<!-- ai-principles:end -->'),
           'ai-assistants': ('<!-- ai-assistants:start -->', '<!-- ai-assistants:end -->'),
           'ai-assistant-tasks': ('<!-- ai-assistant-tasks:start -->', '<!-- ai-assistant-tasks:end -->'),
           'ai-vendor-tiers': ('<!-- ai-vendor-tiers:start -->', '<!-- ai-vendor-tiers:end -->'),
           'ai-vendor-findings': ('<!-- ai-vendor-findings:start -->', '<!-- ai-vendor-findings:end -->'),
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
# Section 2's shared asset and ranking tables, from the program-level AI threat
# assessment. GV-4.2.1 and GV-4.2.2.
sys.path.insert(0, os.path.join(ROOT, 'tools', 'threat-models'))
import ai_assessment  # noqa: E402
tables.update(ai_assessment.tables())
# Section 3's policy table, from the responsible AI policy register. GV-4.3.1 and GV-4.3.2.
import check_principles  # noqa: E402
tables['ai-principles'] = check_principles.table()
# Section 7's assistant table, from each assistant's scope in use-cases.yaml. GV-4.7.1.
import check_assistants  # noqa: E402
tables['ai-assistants'] = check_assistants.table()
tables['ai-assistant-tasks'] = check_assistants.task_table()

# Section 6's supplier tier and finding tables, from the vendor risk register. GV-4.6.1 and GV-4.6.2.
vr = yaml.safe_load(open(os.path.join(HERE, 'vendor-risk.yaml'), encoding='utf-8'))
tables['ai-vendor-tiers'] = ['| Supplier | Starting tier | AI exposures | AI tier |', '|---|---|---|---|']
for s in vr['suppliers']:
    tables['ai-vendor-tiers'].append(f"| {s['id']}: {s['name']} | {s['starting_tier']} | {s['notes']} | {s['ai_tier']} |")
tables['ai-vendor-findings'] = ['| Finding | Supplier | Severity | Treatment | Owner | Target | State |', '|---|---|---|---|---|---|---|']
for f in vr.get('findings') or []:
    how = f['treatment'].capitalize() + (f", routed to {f['routed']}" if f.get('routed') else '')
    tables['ai-vendor-findings'].append(f"| {f['id']}: {f['finding']} | {f['supplier']} | {f['severity']} | {how} | {f['owner']} | {f['target']} | {f['state'].capitalize()} |")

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
