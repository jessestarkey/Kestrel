"""Sweep job logs, service desk tickets, and Confluence pages for exposed secrets. ID-3.5.2.

The daily governance schedule runs this under infra/gitlab/secret-detection/surfaces.yaml.
It reads each surface changed in the lookback window through its API, writes each item's
text to its own file, and runs Gitleaks over them with KESTREL's rules and --redact. It
then reduces each finding to its rule, surface, place, line, and fingerprint, so the
report and the job log never hold a secret. Any finding fails the job, and Splunk raises
it from the group's job events.

Tokens, each read-only and read from Platform Prod's Key Vault:
  GOVERNANCE_TOKEN  read_api at the Maintainer role, which reads every job's log
  SWEEP_JIRA_TOKEN  the sweep account's personal access token in Jira Service Management
  SWEEP_WIKI_TOKEN  the sweep account's personal access token in Confluence

Run in a job: python3 secret_sweep.py infra/gitlab/secret-detection/surfaces.yaml
"""
import datetime as dt, json, os, re, subprocess, sys, tempfile, urllib.parse, urllib.request
import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipeline_guard import GitLab  # noqa: E402

# NOTIONAL: the service desk and Confluence addresses.
JIRA = 'https://servicedesk.plat-prod.az.kestrel.mil'
WIKI = 'https://wiki.plat-prod.az.kestrel.mil'
SAFE = re.compile(r'[^A-Za-z0-9._-]+')


def fetch(url, token, auth='Bearer'):
    head = {'PRIVATE-TOKEN': token} if auth == 'gitlab' else {'Authorization': f'Bearer {token}'}
    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r:
        return r.read().decode('utf-8', 'replace')


def job_logs(api, since):
    """(location, text) for each job in the group that finished since the cutoff."""
    for p in api.get('/groups/kestrel/projects', include_subgroups='true', archived='false'):
        for j in api.get(f"/projects/{p['id']}/jobs", scope=['success', 'failed', 'canceled']):
            if (j.get('finished_at') or '') < since:
                break
            yield f"{p['path_with_namespace']}/-/jobs/{j['id']}", fetch(f"{api.url}/projects/{p['id']}/jobs/{j['id']}/trace", api.token, 'gitlab')


def tickets(token, since):
    """(location, text) for each ticket updated since the cutoff, with its comments."""
    start, jql = 0, f'updated >= "{since[:16].replace("T", " ")}" ORDER BY updated ASC'
    while True:
        q = urllib.parse.urlencode({'jql': jql, 'fields': 'summary,description,comment', 'startAt': start, 'maxResults': 100})
        page = json.loads(fetch(f'{JIRA}/rest/api/2/search?{q}', token))
        for i in page['issues']:
            f = i['fields']
            yield i['key'], '\n'.join([f.get('summary') or '', f.get('description') or ''] + [c.get('body') or '' for c in (f.get('comment') or {}).get('comments', [])])
        start += len(page['issues'])
        if not page['issues'] or start >= page['total']:
            return


def pages(token, since):
    """(location, text) for each page or blog post changed since the cutoff."""
    start, cql = 0, f'type in (page, blogpost) and lastmodified >= "{since[:10]}"'
    while True:
        q = urllib.parse.urlencode({'cql': cql, 'expand': 'body.storage', 'start': start, 'limit': 50})
        page = json.loads(fetch(f'{WIKI}/rest/api/content/search?{q}', token))
        for c in page['results']:
            yield f"{c['space']['key'] if 'space' in c else 'page'}/{c['id']}", c['body']['storage']['value']
        start += page['size']
        if page['size'] == 0 or '_links' in page and 'next' not in page['_links']:
            return


def stage(root, surface, items):
    """Write each item's text to its own file, and return file name to (surface, location)."""
    where = {}
    os.makedirs(os.path.join(root, surface), exist_ok=True)
    for n, (location, text) in enumerate(items):
        name = os.path.join(surface, f'{n:06d}-{SAFE.sub("_", location)[-80:]}.txt')
        open(os.path.join(root, name), 'w', encoding='utf-8').write(text)
        where[name.replace(os.sep, '/')] = (surface, location)
    return where


def normalize(report, where, root, kept):
    """Each Gitleaks finding as the fields the register keeps, and nothing else."""
    out = []
    for f in report:
        rel = os.path.relpath(f['File'], root).replace(os.sep, '/') if os.path.isabs(f['File']) else f['File'].replace(os.sep, '/')
        surface, location = where.get(rel, ('unknown', rel))
        row = {'rule': f['RuleID'], 'surface': surface, 'location': location, 'line': f.get('StartLine'), 'fingerprint': f"{location}:{f['RuleID']}:{f.get('StartLine')}"}
        out.append({k: row[k] for k in kept})
    return sorted(out, key=lambda r: (r['surface'], r['location'], r['line'] or 0))


def gitleaks(root, rules):
    """Gitleaks over the staged files, redacted, as its JSON report."""
    rep = os.path.join(root, 'gitleaks.json')
    subprocess.run(['gitleaks', 'dir', root, '--config', rules, '--redact', '--no-banner', '--exit-code', '0',
                    '--report-format', 'json', '--report-path', rep], check=True)
    return json.load(open(rep, encoding='utf-8')) if os.path.getsize(rep) else []


def main(argv):
    reg = yaml.safe_load(open(argv[0], encoding='utf-8'))
    s = reg['sweep']
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=s['lookback_hours'])).strftime('%Y-%m-%dT%H:%M:%SZ')
    with tempfile.TemporaryDirectory() as root:
        where = {}
        where.update(stage(root, 'job-logs', job_logs(GitLab(os.environ['CI_API_V4_URL'], os.environ['GOVERNANCE_TOKEN']), since)))
        where.update(stage(root, 'service-desk', tickets(os.environ['SWEEP_JIRA_TOKEN'], since)))
        where.update(stage(root, 'confluence', pages(os.environ['SWEEP_WIKI_TOKEN'], since)))
        findings = normalize(gitleaks(root, s['rules']), where, root, s['kept_fields'])
    json.dump({'since': since, 'items': len(where), 'findings': findings}, open(s['report'], 'w', encoding='utf-8'), indent=2)
    for f in findings:
        print(f"{f['surface']} {f['location']} line {f['line']}: {f['rule']}")
    if findings:
        sys.exit(f'{len(findings)} exposed secrets. Rotate each first, then remove it.')
    print(f'No exposed secret in {len(where)} job logs, tickets, and pages since {since}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: secret_sweep.py SURFACES')
    main(sys.argv[1:])
