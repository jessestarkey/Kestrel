"""Check the nShield security world against the KMP. DA-3.4.1 and DA-3.4.3.

The rules, from KMP Sections 3 and 5:
  (1) The world runs in FIPS 140-3 Level 3 mode, with audit logging on and remote
      administration off.
  (2) The administrator card set needs at least two cards, and has more cards than its
      quorum, so one lost card does not lock the world.
  (3) Every card set's holders are distinct, one per card.
  (4) Keys for CCSD row 13 need a quorum of two or more from a set that is never left
      inserted.
  (5) A quorum of one is allowed only for an online service, named with its reason.
  (6) No one holds both an administrator card and an operator card, so administering
      keys stays apart from using them.
  (7) Every module sits at a site where the inventory places the nShield HSMs.

Run from the repository root: python infra/crypto/hsm/check.py
"""
import os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
world = yaml.safe_load(open(os.path.join(HERE, 'security-world.yaml'), encoding='utf-8'))
inventory = yaml.safe_load(open(os.path.join(HERE, '..', 'fips-modules.yaml'), encoding='utf-8'))['modules']
errors = []

w = world['world']
if w.get('mode') != 'FIPS 140-3 Level 3':
    errors.append('world: must run in FIPS 140-3 Level 3 mode')
if w.get('audit_logging') is not True:
    errors.append('world: audit logging must be on')
if w.get('remote_administration') is not False:
    errors.append('world: remote administration must be off')


def card_set(name, s):
    if len(s['holders']) != s['cards'] or len(set(s['holders'])) != len(s['holders']):
        errors.append(f'{name}: needs one distinct holder per card')
    if s['quorum'] >= s['cards']:
        errors.append(f'{name}: needs more cards than its quorum, so one lost card does not lock it')


acs = world['administrator_card_set']
card_set('administrator card set', acs)
if acs['quorum'] < 2:
    errors.append('administrator card set: needs a quorum of at least two')

operators = set()
for s in world['operator_card_sets']:
    card_set(s['name'], s)
    operators.update(s['holders'])
    if s.get('ccsd_row') == 13 and (s['quorum'] < 2 or s['persistent']):
        errors.append(f"{s['name']}: row 13 keys need a quorum of two or more, never left inserted")
    if s['quorum'] < 2 and not (s.get('online') and s.get('reason')):
        errors.append(f"{s['name']}: a quorum of one is allowed only for a named online service with a reason")

both = operators & set(acs['holders'])
if both:
    errors.append(f'these hold both administrator and operator cards: {sorted(both)}')

sites = next(m['location'] for m in inventory if m['id'] == 'nshield-5')
for m in world['modules']:
    if m['site'] not in sites:
        errors.append(f"{m['id']}: {m['site']} is not a site the inventory lists for the nShield HSMs")

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f"security world {w['name']}: {len(world['modules'])} modules, administrator quorum "
      f"{acs['quorum']} of {acs['cards']}, {len(world['operator_card_sets'])} operator card sets")
