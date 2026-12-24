"""Read the findings stores for aggregate.py, and deliver the runs and reports. AP-5.6.1 and
AP-5.6.3, under ASP Section 5.

The findings jobs in infra/pipeline/templates/findings.gitlab-ci.yml call this on the
platform runner. Each subcommand reads or writes one store:
  gitlab OUT          every open finding in the KESTREL group's vulnerability report,
                      through GraphQL, with GOVERNANCE_TOKEN (read_api, Maintainer)
  tickets OUT         the open VULN and EXPO tickets, with SWEEP_JIRA_TOKEN, the read-only
                      service desk account. A Dependency-Track ticket's release is mapped
                      to its application through the intake record the project is named for
  vex DIR             each fielded release's CycloneDX VEX from Dependency-Track, as the
                      findings-reader account, with ACCESS_TOKEN
  run MONTH OUT       the last successful findings run of a month, from its job's artifacts,
                      or none
  sarif DIR           each application's latest IAST SARIF log from its default branch's
                      iast-results jobs (AP-3.2.2), with GOVERNANCE_TOKEN, one file per
                      project and job
  post EVENTS         each event to Splunk's HTTP Event Collector, with SPLUNK_HEC_TOKEN
  deliver DIR         each team's monthly cut as a confidential issue in that team's
                      findings project, with DRIFT_TICKET_TOKEN (api, Reporter), so only
                      the team's members read it
"""
import glob, json, os, re, sys, urllib.parse, urllib.request

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aggregate import TEAM  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GROUP = 'kestrel'
QUERY = '''query($group: ID!, $after: String) { group(fullPath: $group) {
  vulnerabilities(state: [DETECTED, CONFIRMED], first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { title severity state reportType detectedAt project { fullPath } scanner { externalId }
      identifiers { externalType externalId }
      location { ... on VulnerabilityLocationSast { file } ... on VulnerabilityLocationDependencyScanning { file
          dependency { version package { name } } }
        ... on VulnerabilityLocationContainerScanning { image } ... on VulnerabilityLocationDast { hostname path }
        ... on VulnerabilityLocationSecretDetection { file } } } } } }'''
# NOTIONAL: each team's findings project, confirmed on the live instance.
TEAM_PROJECTS = {'Mission Team 1': 'mt1/security-findings', 'Mission Team 2': 'mt2/security-findings',
                 'Platform Team': 'platform/security-findings', 'ML Team': 'ml/security-findings',
                 'Data Team': 'data/security-findings', 'Security Team': 'security/security-findings'}
DT_SUMMARY = re.compile(r'identified: (CVE-\d{4}-\d+|\S+) in (.+) (\S+)$')


def call(url, token, header='Authorization', body=None, method=None, raw=False):
    value = f'Bearer {token}' if header == 'Authorization' else token
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={header: value, 'Content-Type': 'application/json', 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    return data if raw else json.loads(data or b'null')


def gitlab(out):
    url, token, nodes, after = os.environ['CI_API_GRAPHQL_URL'], os.environ['GOVERNANCE_TOKEN'], [], None
    while True:
        page = call(url, token, body={'query': QUERY, 'variables': {'group': GROUP, 'after': after}}, method='POST')
        v = page['data']['group']['vulnerabilities']
        nodes += v['nodes']
        if not v['pageInfo']['hasNextPage']:
            break
        after = v['pageInfo']['endCursor']
    json.dump(nodes, open(out, 'w', encoding='utf-8'))
    print(f'{len(nodes)} open findings in the vulnerability report')


def by_record():
    """A Dependency-Track project name, the intake record's name, to (application key, owner)."""
    apps = yaml.safe_load(open(os.path.join(ROOT, 'infra', 'inventory', 'applications.yaml'), encoding='utf-8'))
    out = {}
    for group in ('applications', 'models'):
        for k, r in (apps.get(group) or {}).items():
            path = os.path.join(ROOT, 'infra', 'jira', 'records', str(r.get('intake')))
            if r.get('intake') and os.path.exists(path):
                rec = yaml.safe_load(open(path, encoding='utf-8')).get('record')
                out[str(rec)] = (k, TEAM.get(r.get('owner'), r.get('owner')))
    return out


def ticket_row(issue, records):
    """One ticket in the form aggregate.tickets() reads."""
    f = issue['fields']
    summary, labels = f['summary'], f.get('labels') or []
    row = {'key': issue['key'], 'summary': summary, 'labels': labels, 'opened': f['created'][:10], 'due': f.get('duedate'),
           'status': 'Done' if f['status']['statusCategory']['key'] == 'done' else 'Open',
           'severity': next((l.split('-', 1)[1].capitalize() for l in labels if l.startswith('cvss-')), 'Unknown')}
    m = DT_SUMMARY.search(summary)
    if summary.startswith('[Dependency-Track]') and m:
        app, owner = records.get(m.group(2), (m.group(2), None))
        row.update(source='dependency-track', cve=m.group(1), application=app, owner=owner, component=f.get('customfield_component') or app)
    elif issue['key'].startswith('EXPO-'):
        row.update(source='attack-surface', asset=(f.get('customfield_asset') or summary.split(' on ')[-1]))
    else:
        row.update(source='stig-risk-tracking' if 'stig' in labels else 'acas', asset=summary.split(' on ')[-1])
    cve = re.search(r'\bCVE-\d{4}-\d{4,}\b', summary)
    if cve and 'cve' not in row:
        row['cve'] = cve.group()
    return row


def tickets(out):
    base, token, rows = 'https://servicedesk.plat-prod.az.kestrel.mil', os.environ['SWEEP_JIRA_TOKEN'], []
    jql = urllib.parse.quote('project in (VULN, EXPO) AND statusCategory != Done')
    records, start = by_record(), 0
    while True:
        page = call(f'{base}/rest/api/2/search?jql={jql}&fields=summary,labels,created,duedate,status&startAt={start}&maxResults=100', token)
        rows += [ticket_row(i, records) for i in page['issues']]
        start += len(page['issues'])
        if start >= page['total'] or not page['issues']:
            break
    json.dump(rows, open(out, 'w', encoding='utf-8'))
    print(f'{len(rows)} open VULN and EXPO tickets')


def vex(out):
    base, token = os.environ['DTRACK_URL'], os.environ['ACCESS_TOKEN']
    os.makedirs(out, exist_ok=True)
    projects = call(f'{base}/api/v1/project/tag/fielded?pageSize=500', token)
    for p in projects:
        doc = call(f"{base}/api/v1/vex/cyclonedx/project/{p['uuid']}", token)
        name = re.sub(r'[^A-Za-z0-9._-]+', '-', f"{p['name']}-{p.get('version', '')}")
        json.dump(doc, open(os.path.join(out, f'{name}.vex.json'), 'w', encoding='utf-8'))
    print(f'{len(projects)} fielded releases read from Dependency-Track')


def run(month, out):
    api, pid, token = os.environ['CI_API_V4_URL'], os.environ['CI_PROJECT_ID'], os.environ['GOVERNANCE_TOKEN']
    for page in range(1, 20):
        jobs = call(f'{api}/projects/{pid}/jobs?scope[]=success&per_page=100&page={page}', token, header='PRIVATE-TOKEN')
        for j in jobs:
            if j['name'] == 'findings-run' and j['created_at'][:7] == month:
                data = call(f"{api}/projects/{pid}/jobs/{j['id']}/artifacts/findings-run.json", token, header='PRIVATE-TOKEN', raw=True)
                open(out, 'wb').write(data)
                print(f"the run of {j['created_at'][:10]} for {month}")
                return
        if not jobs:
            break
    print(f'no findings run in {month}')


def sarif(out):
    """The latest gl-iast-report.sarif of each project's iast-results jobs on its default branch."""
    api, token, n = os.environ['CI_API_V4_URL'], os.environ['GOVERNANCE_TOKEN'], 0
    os.makedirs(out, exist_ok=True)
    for page in range(1, 50):
        projects = call(f'{api}/groups/{GROUP}/projects?include_subgroups=true&archived=false&per_page=100&page={page}', token, header='PRIVATE-TOKEN')
        for p in projects:
            seen = set()
            jobs = call(f"{api}/projects/{p['id']}/jobs?scope[]=success&per_page=100", token, header='PRIVATE-TOKEN')
            for j in jobs:
                if not j['name'].startswith('iast-results') or j['name'] in seen or j.get('ref') != p.get('default_branch'):
                    continue
                seen.add(j['name'])
                data = call(f"{api}/projects/{p['id']}/jobs/{j['id']}/artifacts/gl-iast-report.sarif", token, header='PRIVATE-TOKEN', raw=True)
                name = re.sub(r'[^A-Za-z0-9._-]+', '~', p['path_with_namespace']) + '__' + re.sub(r'[^A-Za-z0-9._-]+', '-', j['name'])
                open(os.path.join(out, f'{name}.sarif'), 'wb').write(data)
                n += 1
        if not projects:
            break
    print(f'{n} IAST logs read')


def post(events):
    url, token, n = os.environ['SPLUNK_HEC_URL'], os.environ['SPLUNK_HEC_TOKEN'], 0
    lines = open(events, encoding='utf-8').read().splitlines()
    for i in range(0, len(lines), 500):
        chunk = '\n'.join(lines[i:i + 500]).encode()
        req = urllib.request.Request(url, data=chunk, headers={'Authorization': f'Splunk {token}'})
        urllib.request.urlopen(req, timeout=120).close()
        n += len(lines[i:i + 500])
    print(f'{n} events posted to Splunk')


def deliver(directory):
    api, token = os.environ['CI_API_V4_URL'], os.environ['DRIFT_TICKET_TOKEN']
    rev = {re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-'): t for t in TEAM_PROJECTS}
    for path in sorted(glob.glob(os.path.join(directory, 'team-*.md'))):
        team = rev.get(os.path.basename(path)[5:-3])
        if not team:
            print(f'{path}: no findings project for this owner, so the Security Team routes it by hand')
            continue
        body = open(path, encoding='utf-8').read()
        project = urllib.parse.quote(TEAM_PROJECTS[team], safe='')
        call(f'{api}/projects/{project}/issues', token, header='PRIVATE-TOKEN', method='POST',
             body={'title': body.splitlines()[0].lstrip('# '), 'description': body, 'confidential': True, 'labels': 'findings-report'})
        print(f'{team}: monthly cut opened in {TEAM_PROJECTS[team]}')


if __name__ == '__main__':
    cmd, *args = sys.argv[1:] or ['']
    fns = {'gitlab': gitlab, 'tickets': tickets, 'vex': vex, 'run': run, 'sarif': sarif, 'post': post, 'deliver': deliver}
    if cmd not in fns:
        sys.exit(__doc__)
    fns[cmd](*args)
