"""Check where the inventory's asset context reaches security operations. DI-1.4.2.

The rules:
  (1) The three workflows the design names, SOC monitoring, vulnerability management,
      and incident response, are each present with an owner.
  (2) Each workflow reads only required tags the inventory schema defines, and says how
      it gets them and what they decide.
  (3) Each workflow's built_in path exists, and each tag a workflow reads, or one of its values,
      appears in that file, so the register cannot claim a use the code or plan does not make.
  (4) The Enterprise Security lookup carries the owning team and mission criticality,
      which the DI-1.4 design says every alert shows.

Run from the repository root: python infra/inventory/check_operations.py [operations.yaml]
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
reg = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'operations.yaml'), encoding='utf-8'))
required = set(yaml.safe_load(open(os.path.join(HERE, 'assets-schema.yaml'), encoding='utf-8'))['required_attributes'])
# A file uses a tag when it names the tag or one of its values, such as mission-critical.
values = {t: [str(v).lower() for v in d.get('allowed', [])] for t, d in yaml.safe_load(open(os.path.join(HERE, 'tagging.yaml'), encoding='utf-8'))['tags'].items()}
errors = []

flows = {w.get('id'): w for w in reg.get('workflows') or []}
for need in ('soc-monitoring', 'vulnerability-management', 'incident-response'):
    if need not in flows or not flows[need].get('owner'):
        errors.append(f'{need}: the design names this workflow, so it needs an entry with an owner')
for wid, w in flows.items():
    for f in ('through', 'decides', 'built_in'):
        if not str(w.get(f) or '').strip():
            errors.append(f'{wid}: needs {f}')
    for t in sorted(set(w.get('reads') or []) - required):
        errors.append(f'{wid}: reads {t}, which is not a required inventory tag')
    path = os.path.join(ROOT, str(w.get('built_in', '')))
    if not os.path.isfile(path):
        errors.append(f"{wid}: {w.get('built_in')} does not exist")
        continue
    text = open(path, encoding='utf-8').read().lower()
    for t in w.get('reads') or []:
        names = [t, t.replace('-', '_'), t.replace('-', ' ')] + [v for v in values.get(t, []) if len(v) > 4]
        if not any(n in text for n in names):
            errors.append(f"{wid}: reads {t}, but {w['built_in']} never uses it")
soc = flows.get('soc-monitoring', {})
if not {'owner-team', 'mission-criticality'} <= set(soc.get('reads') or []):
    errors.append('soc-monitoring: every alert must carry the owning team and mission criticality')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'{len(flows)} security workflows read the inventory, each through code or a plan that uses the tags it names')
