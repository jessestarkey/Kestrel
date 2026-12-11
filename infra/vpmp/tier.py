"""Place every open vulnerability ticket in its VPMP remediation tier. DI-4.8.1 and DI-4.8.2.

The job runs each hour on Platform Prod's cluster, as the CronJob in
infra/kubernetes/dependency-track/vpmp-tiering.yaml. For each open ticket in the service
desk's VULN project it reads the CVE from the summary and the asset's labels, looks the
CVE up in CISA's Known Exploited Vulnerabilities catalog and in CISA Vulnrichment, and
applies tiers.yaml. When the tier or the deadline changes, it replaces the ticket's tier
label, sets its due date, and comments with the inputs it used. A deadline therefore
moves when an input does: a new KEV listing shortens it, and an asset losing its public
exposure lengthens it.

The clock starts when the ticket opened, which is when the finding was discovered, or
when CISA added the flaw to KEV, whichever is earlier.

Run in the cluster:  python3.12 tier.py
Environment: JIRA_URL, and JIRA_TOKEN_FILE naming the mounted personal access token.
"""
import datetime as dt
import json, os, re, sys, urllib.parse, urllib.request
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TIER_LABEL = re.compile(r'^vpmp-(untiered|' + '|'.join(['3-day-triage', '3-day', '14-day', '60-day', 'next-upgrade']) + r')$')
CVE = re.compile(r'\bCVE-\d{4}-\d{4,}\b')


def load(path=os.path.join(HERE, 'tiers.yaml')):
    return yaml.safe_load(open(path, encoding='utf-8'))


def decide(t, exposed, kev, automatable, total, move_up=False, cisa_triage=False):
    """The tier for one finding's inputs."""
    if kev and cisa_triage:
        return '3-day-triage'
    row = next(r for r in t['decision'] if (r['exposed'], r['kev'], r['automatable'], r['total']) == (exposed, kev, automatable, total))
    tier = row['tier']
    order = list(t['tiers'])
    if move_up and tier != '3-day-triage':
        tier = order[max(order.index(tier) - 1, order.index('3-day'))]
    return tier


def vulnrichment_path(cve):
    """CISA Vulnrichment's file for a CVE: the year, then the number with its last three digits as xxx."""
    _, year, number = cve.split('-')
    return f'{year}/{int(number) // 1000}xxx/{cve}.json'


def ssvc(record):
    """(automatable, total) from a Vulnrichment record's CISA-ADP SSVC block, or None when it has none."""
    for adp in record.get('containers', {}).get('adp', []):
        if adp.get('providerMetadata', {}).get('shortName') != 'CISA-ADP':
            continue
        for metric in adp.get('metrics', []):
            other = metric.get('other', {})
            if other.get('type') == 'ssvc':
                opts = {k: v for o in other['content']['options'] for k, v in o.items()}
                return opts.get('Automatable') == 'yes', opts.get('Technical Impact') == 'total'
    return None


def inputs(t, labels, rating):
    """The four inputs and the move-up flag from a ticket's labels and its SSVC rating."""
    automatable, total = rating if rating else (t['unrated']['automatable'], t['unrated']['total'])
    return {
        'exposed': 'exposure-internal' not in labels,
        'automatable': automatable,
        'total': total,
        'move_up': any(m in labels for m in t['move_up']),
    }


def due(t, tier, opened, kev_added=None):
    start = min(opened, kev_added) if kev_added else opened
    return start + dt.timedelta(days=t['tiers'][tier]['days'])


def get_json(url, token=None):
    req = urllib.request.Request(url, headers={'Accept': 'application/json', **({'Authorization': f'Bearer {token}'} if token else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def send(url, token, method, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method=method,
                                 headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
    urllib.request.urlopen(req, timeout=60).close()


def main():
    t = load()
    jira = os.environ['JIRA_URL'].rstrip('/')
    token = open(os.environ['JIRA_TOKEN_FILE'], encoding='utf-8').read().strip()
    kev = {v['cveID']: v for v in get_json(t['sources']['kev'])['vulnerabilities']}
    jql = urllib.parse.quote('project = VULN AND statusCategory != Done')
    start, changed = 0, 0
    while True:
        page = get_json(f'{jira}/rest/api/2/search?jql={jql}&fields=summary,labels,created,duedate&startAt={start}&maxResults=100', token)
        for issue in page['issues']:
            f = issue['fields']
            m = CVE.search(f['summary'])
            labels = set(f['labels'])
            rating, entry = None, None
            if m:
                entry = kev.get(m.group())
                try:
                    rating = ssvc(get_json(f"{t['sources']['vulnrichment']}/{vulnrichment_path(m.group())}"))
                except Exception:
                    rating = None
            x = inputs(t, labels, rating)
            tier = decide(t, x['exposed'], entry is not None, x['automatable'], x['total'], x['move_up'],
                          bool(entry) and entry.get(t['cisa_triage_field']) == 'Yes')
            opened = dt.date.fromisoformat(f['created'][:10])
            deadline = due(t, tier, opened, dt.date.fromisoformat(entry['dateAdded']) if entry else None)
            old = {l for l in labels if TIER_LABEL.match(l)}
            if old == {f'vpmp-{tier}'} and f.get('duedate') == deadline.isoformat():
                continue
            ops = [{'remove': l} for l in old] + [{'add': f'vpmp-{tier}'}]
            send(f"{jira}/rest/api/2/issue/{issue['key']}", token, 'PUT', {'update': {'labels': ops}, 'fields': {'duedate': deadline.isoformat()}})
            send(f"{jira}/rest/api/2/issue/{issue['key']}/comment", token, 'POST', {'body': (
                f"VPMP tier {tier}, due {deadline.isoformat()}. Inputs: exposed {x['exposed']}, in KEV {entry is not None}, "
                f"automatable {x['automatable']}, total control {x['total']}, moved up {x['move_up']}, "
                f"rated by Vulnrichment {rating is not None}."
                + (' Forensic triage is required alongside the fix, under VPMP Section 1.' if tier == '3-day-triage' else ''))})
            changed += 1
        start += len(page['issues'])
        if start >= page['total'] or not page['issues']:
            break
    print(f'{start} open tickets read, {changed} retiered')


if __name__ == '__main__':
    sys.exit(main())
