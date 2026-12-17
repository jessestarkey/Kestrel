"""Check KESTREL's key escrow and recovery register. DA-3.5.4.

The rules, from the DA-3.5 design and KMP Section 3:
  (1) A recovery needs the ISSM's and a Tier 0 administrator's approval, the same pair the
      separation register names, and is performed by two other card holders. It is
      allowed only when the operational key is lost, destroyed, or unusable, is recorded,
      and tells the Security Team.
  (2) Each escrowed key class sits at a site other than the one it operates at, behind a
      card set of the security world whose quorum is two or more, and names how it is
      restored, how it is rehearsed, and the file that sets it up.
  (3) The backup job keys' escrow is the one the backup key settings declare, and both
      sides name the alternate site.
  (4) The rehearsal runs at least each year, at the alternate site. A key left out of
      escrow says why.
  (5) KMP Section 3 and the runbook both name this file, and the runbook states every
      condition and both approvers.

Run from the repository root: python infra/crypto/keys/check_escrow.py [repository-root]
"""
import os, sys

import yaml

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def load(*parts):
    return yaml.safe_load(open(os.path.join(ROOT, *parts), encoding='utf-8'))


def text(*parts):
    return open(os.path.join(ROOT, *parts), encoding='utf-8').read()


reg = load('infra', 'crypto', 'keys', 'escrow.yaml')
sep = load('infra', 'crypto', 'keys', 'separation.yaml')
world = load('infra', 'crypto', 'hsm', 'security-world.yaml')
backup = load('infra', 'backup', 'security.yaml')
kmp = text('tools', 'github', 'wiki', 'Key-Management-Plan.md')
runbook = text('tools', 'github', 'wiki', 'Key-Escrow-and-Recovery.md')
errors = []

# (1) Approval.
ap = reg.get('approval') or {}
er = sep.get('escrow_recovery') or {}
if ap.get('approvers') != er.get('approvers') or 'ISSM' not in (ap.get('approvers') or []) \
        or not any('Tier 0' in a for a in ap.get('approvers') or []):
    errors.append('approval: the approvers must be the ISSM and a Tier 0 administrator, as the separation register names them')
if ap.get('performers') != er.get('performers') or 'other than' not in str(ap.get('performers')):
    errors.append('approval: the performers must be card holders other than the approvers, as the separation register names them')
if sorted(ap.get('conditions') or []) != ['destroyed', 'lost', 'unusable']:
    errors.append('approval: a recovery is allowed only when the key is lost, destroyed, or unusable')
if not ap.get('record') or ap.get('notify') != 'Security Team':
    errors.append('approval: a recovery is recorded and the Security Team is told')

# (2) and (3) Escrowed key classes.
sets = {'administrator': world.get('administrator_card_set') or {}}
sets.update({s['name']: s for s in world.get('operator_card_sets') or []})
ids = [k.get('id') for k in reg.get('escrowed') or []]
for k in reg.get('escrowed') or []:
    where = k.get('id') or '(no id)'
    if ids.count(k.get('id')) != 1:
        errors.append(f'{where}: needs a unique ID')
    missing = [f for f in ('protects', 'operational', 'operational_site', 'escrow', 'escrow_site', 'guarded_by',
                           'restores_by', 'rehearsed_by', 'source') if not k.get(f)]
    if missing:
        errors.append(f'{where}: missing {", ".join(missing)}')
        continue
    if k['escrow_site'] == k['operational_site']:
        errors.append(f'{where}: its escrow copy sits at {k["escrow_site"]}, the same site it operates at')
    s = sets.get(k['guarded_by'])
    if not s:
        errors.append(f'{where}: card set {k["guarded_by"]} is not in the security world')
    elif (s.get('quorum') or 0) < 2:
        errors.append(f'{where}: card set {k["guarded_by"]} needs a quorum of two or more for split knowledge')
    if not os.path.exists(os.path.join(ROOT, k['source'])):
        errors.append(f'{where}: its source {k["source"]} does not exist')
veeam = ((backup.get('keys') or {}).get('veeam') or {})
bj = next((k for k in reg.get('escrowed') or [] if k.get('id') == 'backup-job-keys'), None)
if not bj:
    errors.append('backup-job-keys: the backup job keys must be escrowed, since their loss leaves every backup set unreadable')
elif 'kept at the alternate site' not in str(veeam.get('escrow')) or bj.get('escrow_site') != 'alternate site':
    errors.append('backup-job-keys: the backup key settings and this register must both escrow at the alternate site')

# (4) Rehearsal and keys left out.
rh = reg.get('rehearsal') or {}
if not isinstance(rh.get('cadence_days'), int) or rh['cadence_days'] > 365:
    errors.append('rehearsal: recovery is rehearsed at least each year')
if rh.get('site') != 'alternate site' or not rh.get('first_due'):
    errors.append('rehearsal: names its first due date and runs at the alternate site')
for n in reg.get('not_escrowed') or []:
    if not n.get('key') or not n.get('why'):
        errors.append(f'not escrowed: {n.get("key") or "(no key)"} must say why')

# (5) The plan and the runbook.
if 'escrow.yaml' not in kmp or '(Key-Escrow-and-Recovery)' not in kmp:
    errors.append('KMP Section 3: must name the escrow register and link the Key Escrow and Recovery runbook')
for c in ap.get('conditions') or []:
    if c not in runbook:
        errors.append(f'runbook: does not state the condition "{c}"')
if 'ISSM' not in runbook or 'Tier 0 administrator' not in runbook or 'escrow.yaml' not in runbook:
    errors.append('runbook: must name both approvers and the escrow register')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'Key escrow: {len(ids)} escrowed key classes, each away from its site and behind a quorum, '
      f'recovered only on the ISSM\'s and a Tier 0 administrator\'s approval, and rehearsed every {rh["cadence_days"]} days')
