"""Decide which accounts are dormant, orphaned, or possible duplicates. ID-1.8.3 and
ID-1.8.4, under AMP Section 4 and infra/identity/hygiene.yaml.

account-hygiene.yml passes every account in the KESTREL OU, the last sign-in lookup as
Splunk's json_rows export returns it, the DoD ID numbers in the latest full personnel
extracts, the service accounts the non-person entity inventory holds, and the Entra ID
cloud-only members as Microsoft Graph returns them. The decisions are:
  disable     an enabled account dormant past the disable threshold, or one with no owner
  remove      an account dormant past the removal threshold
  tier0       a Tier 0 account that would be disabled or removed, for the Tier 0
              administrators to act on, since the job never changes one
  duplicates  accounts that may belong to one person, for IT Operations to reconcile
  halt        why the run stopped instead, when the lookup is stale or the disables
              would pass the guard

Break-glass accounts and canary accounts are never decided on. A halted run still reports duplicates, since
those change nothing.

Usage: python account_hygiene.py input.json   (prints the decisions as JSON)
"""
import datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'hygiene.yaml'), encoding='utf-8'))
BREAK_GLASS = yaml.safe_load(open(os.path.join(HERE, 'break-glass.yaml'), encoding='utf-8'))
DECEPTION = yaml.safe_load(open(os.path.join(HERE, '..', 'deception', 'deception.yaml'), encoding='utf-8'))


def canary_names():
    """Each canary directory account, which no one signs in with by design. DE-1.5.1."""
    return {str(h['reference']).lower() for h in DECEPTION['honeytokens'] if h['kind'] == 'directory-account'}


def break_glass_names():
    """Every break-glass account's sAMAccountName and user principal name."""
    out = set()
    for s in BREAK_GLASS.get('sets') or []:
        for a in s.get('accounts') or []:
            out |= {str(a[k]).lower() for k in ('sam', 'upn') if a.get(k)}
    return out


def when(v):
    """A time from an ISO string or from Splunk's epoch seconds."""
    if v in (None, ''):
        return None
    try:
        return dt.datetime.fromtimestamp(float(v), dt.timezone.utc).replace(tzinfo=None)
    except ValueError:
        return dt.datetime.fromisoformat(str(v).replace('Z', ''))


def from_lookup(data):
    """Each account's last sign-in, and when the lookup was built, from the json_rows export."""
    lk = data.get('lookup') or {}
    rows = [dict(zip(lk.get('fields') or [], r)) for r in lk.get('rows') or []]
    seen = {str(r.get('account', '')).lower(): r.get('last_sign_in') for r in rows}
    built = max((when(r.get('built')) for r in rows if r.get('built')), default=None)
    return seen, built


def decide(data):
    d = REG['dormancy']
    now = when(data['now'])
    out = {'disable': [], 'remove': [], 'tier0': [], 'duplicates': [], 'halt': []}
    skip = break_glass_names() | canary_names()
    extract = {str(i) for i in data.get('extract_ids') or []}
    services = {str(s).lower() for s in data.get('service_accounts') or []}
    seen_at, built = from_lookup(data)
    if not built or (now - built).total_seconds() > d['stale_after_hours'] * 3600:
        out['halt'].append(f"the last sign-in lookup was built {built.isoformat() if built else 'never'}, more than {d['stale_after_hours']} hours ago")

    accounts = [a for a in data['accounts'] if str(a['sam']).lower() not in skip and str(a.get('upn', '')).lower() not in skip]
    for a in accounts:
        times = [t for t in (when(seen_at.get(str(a['sam']).lower())), when(a.get('created'))) if t]
        idle = (now - max(times)).days if times else None
        decision, reason = None, None
        if a.get('kind') == 'service':
            if a.get('enabled') and str(a['sam']).lower() not in services:
                decision, reason = 'disable', 'orphaned: the non-person entity inventory does not hold it'
        elif a.get('enabled') and not a.get('dod_id'):
            decision, reason = 'disable', 'orphaned: it carries no DoD ID number'
        elif a.get('enabled') and str(a['dod_id']) not in extract:
            decision, reason = 'disable', 'orphaned: no source extract holds its DoD ID number'
        if idle is not None and idle >= d['remove_days']:
            decision, reason = 'remove', f'dormant {idle} days'
        elif not decision and a.get('enabled') and idle is not None and idle >= d['disable_days']:
            decision, reason = 'disable', f'dormant {idle} days'
        if not decision:
            continue
        rec = {'sam': a['sam'], 'reason': reason}
        if a.get('tier0'):
            out['tier0'].append(dict(rec, action=decision))
        else:
            out[decision].append(rec)

    enabled = sum(1 for a in accounts if a.get('enabled') and not a.get('tier0'))
    if len(out['disable']) > max(d['halt_minimum'], d['halt_share'] * enabled):
        out['halt'].append(f"{len(out['disable'])} disables of {enabled} enabled accounts passes the guard")
    if out['halt']:
        out['disable'], out['remove'], out['tier0'] = [], [], []

    # ID-1.8.4. Candidates only, never acted on.
    live = [a for a in accounts if a.get('enabled') and a.get('kind') != 'service']
    groups = {}
    for a in live:
        if a.get('dod_id'):
            groups.setdefault((str(a['dod_id']), a.get('tier', 'user')), []).append(a['sam'])
    out['duplicates'] += [{'rule': 'same-anchor', 'accounts': sorted(v)} for v in groups.values() if len(v) > 1]
    mail = {str(a.get('email', '')).lower(): a['sam'] for a in live if a.get('email')}
    for c in data.get('cloud_only') or []:
        if str(c.get('mail') or '').lower() in mail:
            out['duplicates'].append({'rule': 'cloud-shadow', 'accounts': sorted([mail[str(c['mail']).lower()], c['userPrincipalName']])})
    anchored = {(str(a.get('given', '')).lower(), str(a.get('surname', '')).lower(), str(a.get('email', '')).lower()): a['sam']
                for a in live if a.get('dod_id')}
    for a in live:
        key = (str(a.get('given', '')).lower(), str(a.get('surname', '')).lower(), str(a.get('email', '')).lower())
        if not a.get('dod_id') and key in anchored:
            out['duplicates'].append({'rule': 'unanchored-match', 'accounts': sorted([anchored[key], a['sam']])})
    return out


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = sys.stdin if sys.argv[1] == '/dev/stdin' else open(sys.argv[1], encoding='utf-8')
    print(json.dumps(decide(json.load(src)), indent=2))
