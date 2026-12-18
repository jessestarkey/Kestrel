"""Find resources that lost their owner or their use, and route each one. DI-2.3.2.

Each week, under orphans.yaml and CMP Section 3, it reads:
  discovered   Azure Resource Graph's resources, from queries/cloud-resources.kql
  inventory    the inventory export, from assets_export.py
  activity     each resource's last activity, from queries/resource-activity.kql
  claims       the claims recorded on Orphaned Resource requests: asset, team, reason, until
and the state the last run left. It writes one line per orphan for Splunk, and a ticket
plan: an Orphaned Resource request for each new orphan, and a Decommissioning request for
each orphan still unclaimed after its claim window. An orphan that is fixed, claimed, or
gone is written once as resolved.

Run: python infra/inventory/orphans.py OUT --discovered F --inventory F --activity F
       [--claims F] [--state F] [--tickets F] [--now ISO] [--jira-url URL]
"""
import argparse, datetime as dt, json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TEAMS = set(yaml.safe_load(open(os.path.join(HERE, 'tagging.yaml'), encoding='utf-8'))['tags']['owner-team']['allowed'])
ISO = '%Y-%m-%dT%H:%M:%SZ'


def day(s):
    return dt.datetime.strptime(s[:19].replace(' ', 'T') + 'Z', ISO).replace(tzinfo=dt.timezone.utc) if s else None


def norm(row):
    """A row with the schema's tag names, whichever export it came from."""
    return {k.replace('_', '-') if k in ('owner_team', 'mission_criticality', 'recovery_objective', 'end_of_support') else k: v for k, v in row.items()}


def claims_of(data):
    """Claims from the service desk's search response, or a list already in claim form.

    NOTIONAL: the custom field names, confirmed on the live service desk.
    """
    if isinstance(data, dict):
        return [{'asset': f.get('customfield_asset') or '', 'team': f.get('customfield_owner_team') or '', 'until': f.get('customfield_claimed_until') or ''}
                for f in (i.get('fields', {}) for i in data.get('issues', [])) if f.get('customfield_asset')]
    return data


def run(reg, discovered, inventory, activity, claims, state, now):
    """(lines, new state, ticket plan)."""
    held = {r['id'].lower(): norm(r) for r in inventory if r.get('id') and r.get('status') != 'retired'}
    found = {r['id'].lower(): norm(r) for r in discovered}
    last = {a['id'].lower(): day(a['last_activity']) for a in activity}
    claimed = {c['asset'].lower(): c for c in claims
               if day(c['until']) and now < day(c['until']) <= now + dt.timedelta(days=reg['claim_max_days'])}
    stamp = now.strftime(ISO)
    lines, current, plan = [], {}, {'open': [], 'decommission': []}
    unrecorded, seen_before = {}, state.get('_unrecorded_seen', {})
    for rid in sorted(set(found) | set(held) | {k for k in state if not k.startswith('_')}):
        r = {**held.get(rid, {}), **found.get(rid, {})}
        prior = state.get(rid, {})
        why = []
        if rid not in found and rid not in held:
            # Retired, or gone from Azure, so the orphan is resolved.
            lines.append({'time': stamp, 'kind': 'orphan', 'status': 'resolved', 'asset': rid, 'first_flagged': prior.get('first_flagged')})
            continue
        if r.get('owner-team') not in TEAMS:
            why.append('unowned')
        # The hourly inventory sync adds a new resource, so one still unrecorded after a
        # week means the sync cannot attribute it.
        if rid in found and rid not in held:
            unrecorded[rid] = seen_before.get(rid, stamp)
            if day(unrecorded[rid]) <= now - dt.timedelta(days=7):
                why.append('unrecorded')
        if rid in found and str(r.get('type', '')).lower() not in reg['idle_exempt_types']:
            seen = last.get(rid)
            if seen is None or seen < now - dt.timedelta(days=reg['idle_days']):
                why.append('idle')
        if rid in claimed:
            why = [w for w in why if w == 'unowned']
        if not why:
            if prior and prior.get('reasons'):
                lines.append({'time': stamp, 'kind': 'orphan', 'status': 'resolved', 'asset': rid, 'first_flagged': prior['first_flagged']})
            continue
        team = r.get('owner-team') if r.get('owner-team') in TEAMS else reg['tickets']['fallback_team']
        first = prior.get('first_flagged') or stamp
        claim_by = (day(first) + dt.timedelta(days=reg['claim_days'])).strftime(ISO)
        overdue = now >= day(claim_by) and rid not in claimed
        current[rid] = {'first_flagged': first, 'reasons': why, 'claim_by': claim_by, 'decommission_opened': prior.get('decommission_opened', False)}
        lines.append({'time': stamp, 'kind': 'orphan', 'status': 'overdue' if overdue else 'open', 'asset': rid, 'name': r.get('name', rid.rsplit('/', 1)[-1]),
                      'type': r.get('type', ''), 'subscription': r.get('subscription', ''), 'owner_team': team, 'reasons': why,
                      'last_activity': last[rid].strftime(ISO) if last.get(rid) else None, 'first_flagged': first, 'claim_by': claim_by})
        if not prior.get('reasons'):
            plan['open'].append({'asset': rid, 'team': team, 'request': reg['tickets']['orphan_request'],
                                 'summary': f"[{rid.rsplit('/', 1)[-1]}] orphaned: {', '.join(why)}. Claim or retire by {claim_by[:10]}"})
        if overdue and not prior.get('decommission_opened'):
            current[rid]['decommission_opened'] = True
            plan['decommission'].append({'asset': rid, 'team': team, 'request': reg['tickets']['decommission_request'],
                                         'summary': f"[{rid.rsplit('/', 1)[-1]}] unclaimed orphan past {claim_by[:10]}: retire under decommissioning.yaml"})
    current['_unrecorded_seen'] = unrecorded
    return lines, current, plan


def send(plan, url, token, desk, types):
    """Open each planned request on the service desk. types maps a request name to its ID."""
    import urllib.request
    for r in plan['open'] + plan['decommission']:
        body = {'serviceDeskId': desk, 'requestTypeId': types[r['request']],
                'requestFieldValues': {'summary': r['summary'], 'description': f"Asset: {r['asset']}. Owning team: {r['team']}. Under infra/inventory/orphans.yaml."}}
        urllib.request.urlopen(urllib.request.Request(url + '/rest/servicedeskapi/request', data=json.dumps(body).encode(), method='POST',
                                                      headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}), timeout=30)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    for f in ('discovered', 'inventory', 'activity'):
        ap.add_argument(f'--{f}', required=True)
    ap.add_argument('--claims')
    ap.add_argument('--state')
    ap.add_argument('--tickets')
    ap.add_argument('--now')
    ap.add_argument('--jira-url', help='send the ticket plan, with JIRA_TOKEN, SERVICE_DESK_ID, ORPHAN_REQUEST_TYPE_ID, and DECOMMISSION_REQUEST_TYPE_ID from the environment')
    ap.add_argument('--register', default=os.path.join(HERE, 'orphans.yaml'))
    a = ap.parse_args(argv)
    read = lambda p, d: json.load(open(p, encoding='utf-8')) if p and os.path.exists(p) else d
    now = day(a.now) if a.now else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    lines, state, plan = run(yaml.safe_load(open(a.register, encoding='utf-8')), read(a.discovered, []), read(a.inventory, []),
                             read(a.activity, []), claims_of(read(a.claims, [])), read(a.state, {}), now)
    # One line per run, so Splunk can tell a run with no orphans from a job that stopped.
    lines.append({'time': now.strftime(ISO), 'kind': 'run', 'orphans': sum(1 for x in lines if x['status'] != 'resolved'),
                  'opened': len(plan['open']), 'decommission': len(plan['decommission'])})
    with open(a.out, 'a', encoding='utf-8') as f:
        for line in lines:
            f.write(json.dumps(line) + '\n')
    if a.state:
        json.dump(state, open(a.state, 'w', encoding='utf-8'), indent=1)
    if a.tickets:
        json.dump(plan, open(a.tickets, 'w', encoding='utf-8'), indent=1)
    if a.jira_url:
        reg = yaml.safe_load(open(a.register, encoding='utf-8'))['tickets']
        send(plan, a.jira_url, os.environ['JIRA_TOKEN'], os.environ['SERVICE_DESK_ID'],
             {reg['orphan_request']: os.environ['ORPHAN_REQUEST_TYPE_ID'], reg['decommission_request']: os.environ['DECOMMISSION_REQUEST_TYPE_ID']})
    print(f"{lines[-1]['orphans']} orphans, {len(plan['open'])} new, {len(plan['decommission'])} to decommission")
    return 0


if __name__ == '__main__':
    sys.exit(main())
