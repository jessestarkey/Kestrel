"""Decide whether a Splunk SOAR playbook may disable an account or suspend an identity.
RS-3.1.1 and RS-3.1.3, under IRP Section 5.

The account-disable and identity-suspend steps call this before they call Microsoft
Graph. The SOAR identity's Graph permissions are tenant-wide for users, so the guard is
what keeps a playbook off the objects IRP Section 5 puts beyond it. It reads the directory
object (userPrincipalName or appId, and the IDs of the groups it belongs to) and answers
with one of two decisions:
  approval  the playbook waits for the Security Team's approval, as every identity
            action does under IRP Section 5
  refuse    no playbook may act, and the reason says who acts instead
An object refuses when it is a break-glass account, a member of the Tier 0 account group
or the break-glass group, one of SOAR's own identities, or a service principal the SOAR
identity does not own. An object the guard cannot identify also refuses.

Run: python infra/response/identity_guard.py object.json
It prints the decision as JSON and exits 3 for approval and 4 for refuse.
"""
import json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EXIT = {'approval': 3, 'refuse': 4}
# SOAR's own identities, from the non-person entity inventory, so a new one is refused
# as soon as it is entered there. RS-3.2.2.
SOAR_APPS = {a['name'] for a in yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'workloads.yaml'), encoding='utf-8')).get('application_identities') or [] if a.get('soar')}


def protected():
    """The break-glass UPNs and the Tier 0 account group's ID, from the identity code."""
    bg = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'break-glass.yaml'), encoding='utf-8'))
    upns = {a['upn'].lower() for s in bg['sets'] for a in s.get('accounts') or [] if a.get('upn')}
    tfvars = open(os.path.join(ROOT, 'infra', 'identity', 'entra', 'kestrel.auto.tfvars'), encoding='utf-8').read()
    m = re.search(r'tier0_accounts\s*=\s*"([^"]+)"', tfvars)
    return upns, {m.group(1)} if m else set(), bg.get('cloud_group')


def decide(obj):
    upns, tier0_groups, bg_group = protected()
    kind = obj.get('kind')
    groups = set(obj.get('memberOf') or [])
    names = {str(g).lower() for g in obj.get('memberOfNames') or []}
    if kind == 'user':
        upn = str(obj.get('userPrincipalName') or '').lower()
        if not upn:
            return {'decision': 'refuse', 'reason': 'The object names no user, so the guard cannot tell what it is'}
        if upn in upns or (bg_group and bg_group.lower() in names):
            return {'decision': 'refuse', 'target': upn, 'reason': 'A break-glass account. Only its custodians act on it, under AMP Section 11'}
        if groups & tier0_groups:
            return {'decision': 'refuse', 'target': upn, 'reason': 'A Tier 0 account. A Tier 0 administrator disables it from a privileged access workstation'}
        return {'decision': 'approval', 'target': upn, 'reason': 'Every account action waits for the Security Team under IRP Section 5'}
    if kind == 'servicePrincipal':
        name = obj.get('displayName') or obj.get('appId')
        if not name:
            return {'decision': 'refuse', 'reason': 'The object names no service principal'}
        if name in SOAR_APPS:
            return {'decision': 'refuse', 'target': name, 'reason': "SOAR may not suspend its own identities"}
        if groups & tier0_groups:
            return {'decision': 'refuse', 'target': name, 'reason': 'A Tier 0 identity. A Tier 0 administrator suspends it'}
        if 'KESTREL SOAR Identity Containment' not in (obj.get('owners') or []):
            return {'decision': 'refuse', 'target': name, 'reason': "SOAR does not own this identity, so its owning team suspends it at the incident lead's direction"}
        return {'decision': 'approval', 'target': name, 'reason': 'Every identity suspension waits for the Security Team under IRP Section 5'}
    return {'decision': 'refuse', 'reason': f'{kind!r} is not a user or a service principal'}


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = decide(json.load(open(sys.argv[1], encoding='utf-8')))
    print(json.dumps(out, indent=2))
    sys.exit(EXIT[out['decision']])
