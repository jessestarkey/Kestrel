"""Record every endpoint response action, and the ones that break the response baseline.
DI-5.5.3 to DI-5.5.6, under infra/endpoint/response.yaml and IRP Section 5.

Each hour watch-endpoint-response.yml exports Defender for Endpoint's machine actions and
machines from its API, and runs this. It writes one JSON line per action for Splunk, timed at the action, so
every isolation, scan, file quarantine, and live response a responder or playbook takes is
searchable beside the incident, and one line per finding:
  tier0-action      an action on a Tier 0 or ungrouped host by anyone but a Tier 0
                    administrator account, whose name starts with the Tier 0 prefix
  isolation-ageing  a host isolated for alert_after_days or more, which Microsoft releases
                    on its own at auto_release_days, so the incident lead renews or releases it
  ungrouped         an onboarded host in Ungrouped devices, whose tag is missing
  unknown-group     a host in a device group the baseline does not have
  live-response-uncited
                    a live response session opened through the API whose comment names
                    no incident record, since every session serves one (DI-5.5.6)
The detections in infra/splunk/detections/endpoint-response.yaml raise each finding.

Run: python infra/endpoint/response_actions.py OUT --actions F --machines F [--now ISO]
"""
import argparse, datetime as dt, json, os, re, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ISO = '%Y-%m-%dT%H:%M:%SZ'


def when(s):
    # The API writes times such as 2028-11-02T14:01:22.1234567Z.
    return dt.datetime.strptime(str(s)[:19], '%Y-%m-%dT%H:%M:%S')


def items(path):
    data = json.load(open(path, encoding='utf-8'))
    return data.get('value', data) if isinstance(data, dict) else data


def findings(actions, machines, response, prefix, now):
    groups = {g['name']: g for g in response['device_groups']}
    tier0 = {g['name'] for g in groups.values() if g.get('rank') == 1 or g['name'].startswith('Ungrouped')}
    iso = response['actions']['isolate']
    # The pattern is anchored for a bare ID, so the comment is searched for the ID alone.
    incident = re.compile(r'\b' + response['live_response']['incident_pattern'].strip('^$') + r'\b')
    by_id = {m.get('id'): m for m in machines}
    out = []
    for a in actions:
        m = by_id.get(a.get('machineId'), {})
        group = m.get('rbacGroupName')
        who = str(a.get('requestor') or '')
        if group in tier0 and a.get('status') != 'Failed' and not who.lower().startswith(prefix):
            out.append({'finding': 'tier0-action', 'host': a.get('computerDnsName'), 'device_group': group,
                        'type': a.get('type'), 'requestor': who, 'at': a.get('creationDateTimeUtc')})
        if a.get('type') == 'LiveResponse' and a.get('status') != 'Failed' and not incident.search(str(a.get('requestorComment') or '')):
            out.append({'finding': 'live-response-uncited', 'host': a.get('computerDnsName'), 'device_group': group,
                        'requestor': who, 'at': a.get('creationDateTimeUtc')})
    # The latest isolate or release decides whether a host is isolated now.
    last = {}
    for a in sorted(actions, key=lambda a: str(a.get('creationDateTimeUtc'))):
        if a.get('type') in ('Isolate', 'Unisolate') and a.get('status') == 'Succeeded':
            last[a.get('machineId')] = a
    for mid, a in last.items():
        if a['type'] == 'Isolate':
            days = (now - when(a['creationDateTimeUtc'])).days
            if days >= iso['alert_after_days']:
                out.append({'finding': 'isolation-ageing', 'host': a.get('computerDnsName'), 'isolated_days': days,
                            'releases_in_days': max(iso['auto_release_days'] - days, 0), 'requestor': a.get('requestor')})
    for m in machines:
        if m.get('onboardingStatus', 'Onboarded') != 'Onboarded':
            continue
        g = m.get('rbacGroupName')
        if g and g.startswith('Ungrouped'):
            out.append({'finding': 'ungrouped', 'host': m.get('computerDnsName'), 'tags': m.get('machineTags') or []})
        elif g not in groups:
            out.append({'finding': 'unknown-group', 'host': m.get('computerDnsName'), 'device_group': g})
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--actions', required=True)
    p.add_argument('--machines', required=True)
    p.add_argument('--now')
    a = p.parse_args(argv)
    now = dt.datetime.strptime(a.now, ISO) if a.now else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    response = yaml.safe_load(open(os.path.join(HERE, 'response.yaml'), encoding='utf-8'))
    priv = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'identity', 'privileged.yaml'), encoding='utf-8'))
    prefix = priv['tier_model']['tier0']['account_prefix']
    actions, machines = items(a.actions), items(a.machines)
    found = findings(actions, machines, response, prefix, now)
    by_id = {m.get('id'): m for m in machines}
    with open(a.out, 'a', encoding='utf-8') as f:
        for x in actions:
            m = by_id.get(x.get('machineId'), {})
            f.write(json.dumps({'time': when(x.get('creationDateTimeUtc')).strftime(ISO), 'kind': 'action', 'id': x.get('id'), 'type': x.get('type'), 'status': x.get('status'),
                                'host': x.get('computerDnsName'), 'device_group': m.get('rbacGroupName'),
                                'requestor': x.get('requestor'), 'comment': x.get('requestorComment'),
                                }) + '\n')
        for x in found:
            f.write(json.dumps(dict({'time': now.strftime(ISO), 'kind': 'finding'}, **x)) + '\n')
        f.write(json.dumps({'time': now.strftime(ISO), 'kind': 'run', 'actions': len(actions), 'findings': len(found)}) + '\n')
    print(f'{len(actions)} actions recorded, {len(found)} findings')
    return 0


if __name__ == '__main__':
    sys.exit(main())
