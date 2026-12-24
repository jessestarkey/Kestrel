"""Hold generated threat model drafts to their review gate. AP-1.4.6, under ASP Section 2.

The rules:
  (1) A draft under tools/threat-models/drafts/ carries the generator's draft block, names
      no register entry, and keeps its TODO fields until it is accepted, so no generated
      draft reads as a reviewed model.
  (2) An accepted draft names the person who reviewed it, in the role of the owning team's
      threat modeling champion or the PMO ISSE, never the generator or an agent, records
      at least one correction or says none was needed, and resolves every TODO and peer.
  (3) No spec under tools/threat-models/models/ still carries a draft block, so a draft
      reaches the register only once a person has made it the model.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python tools/threat-models/check_drafts.py [root]
"""
import glob, os, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROLES = ('champion', 'PMO ISSE')


def errors(root=ROOT):
    errs = []
    champions = {c['champion'] for c in yaml.safe_load(open(os.path.join(root, 'threat-models', 'champions.yaml'), encoding='utf-8'))['champions']}
    drafts = sorted(glob.glob(os.path.join(root, 'tools', 'threat-models', 'drafts', '*.yaml')))
    for p in drafts:
        name = os.path.basename(p)
        d = yaml.safe_load(open(p, encoding='utf-8')) or {}
        b = d.get('draft') or {}
        if b.get('generated_by') != 'tools/threat-models/generate.py':
            errs.append(f'(1) {name}: carries no generator draft block')
            continue
        if d.get('register'):
            errs.append(f'(1) {name}: a draft names no register entry')
        if not b.get('accepted'):
            continue
        who, role = str(b.get('reviewed_by') or ''), b.get('role')
        if role not in ROLES or not who or 'generate' in who or 'agent' in who.lower():
            errs.append(f'(2) {name}: accepted by {who or "nobody"}, not a champion or the PMO ISSE')
        if role == 'champion' and who not in champions:
            errs.append(f'(2) {name}: {who} is not a designated champion')
        if role == 'PMO ISSE' and who != 'Jordan Ellery':
            errs.append(f'(2) {name}: {who} is not the PMO ISSE')
        if not b.get('corrections'):
            errs.append(f'(2) {name}: records no correction, nor that none was needed')
        if 'TODO' in yaml.safe_dump({k: v for k, v in d.items() if k != 'draft'}) or b.get('unresolved'):
            errs.append(f'(2) {name}: accepted with a TODO field or an unresolved peer')
    for p in sorted(glob.glob(os.path.join(root, 'tools', 'threat-models', 'models', '*.yaml'))):
        if 'draft' in (yaml.safe_load(open(p, encoding='utf-8')) or {}):
            errs.append(f'(3) {os.path.basename(p)}: a model spec still carries a draft block')
    return errs, len(drafts)


if __name__ == '__main__':
    errs, n = errors()
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    print(f'{n} generated threat model draft(s), none counted as a model until a champion or the PMO ISSE accepts it')
