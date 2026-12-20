"""Prove the findings run merges, closes, correlates, tiers, ranks, trends, and reports as
ASP Section 5 says. AP-5.6.1 to AP-5.6.3.

Runs aggregate.py on the fixtures, with a fixed run date far from the demo clock's
concerns, and checks each rule on the result.

Run from the repository root: python infra/findings/test_findings.py
"""
import copy, json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import aggregate, collect, report  # noqa: E402
import ranking  # noqa: E402

FX = os.path.join(HERE, 'fixtures')
load = lambda n: json.load(open(os.path.join(FX, n), encoding='utf-8'))
ON = '2028-11-01'
failed = []


def expect(name, ok):
    print(('ok      ' if ok else 'FAILED  ') + name)
    if not ok:
        failed.append(name)


def go(nodes=None, tickets=None, previous=(), kev=None):
    import glob
    return aggregate.run(load('gitlab-vulnerabilities.json') if nodes is None else nodes,
                         load('tickets.json') if tickets is None else tickets,
                         sorted(glob.glob(os.path.join(FX, 'vex', '*.json'))),
                         {v['cveID'] for v in load('kev.json')['vulnerabilities']} if kev is None else kev,
                         list(previous), ON, asset_rows=load('assets.json'))


r = go()
f = {x['weakness']: x for x in r['findings']}

# AP-5.6.1: one record per component and weakness, every source kept.
jinja = f.get('CVE-2028-4101')
expect('the scanner finding and its Dependency-Track ticket merge into one record',
       jinja is not None and sum(1 for x in r['findings'] if x['weakness'] == 'CVE-2028-4101') == 1
       and jinja['sources'] == ['dependency', 'dependency-track'] and jinja['ticket'] == 'VULN-601')
expect('a VEX not_affected statement closes the matching finding', 'CVE-2028-4202' not in f)
expect('a dismissed finding and a closed ticket stay out', 'CWE-117' not in f and 'CVE-2028-1187' not in f)
expect('the IaC scanner\'s finding is read and named as IaC', any(x['sources'] == ['iac'] for x in r['findings']))
expect('an ACAS host finding and a STIG rule arrive through their tickets',
       f.get('CVE-2028-1300', {}).get('sources') == ['acas'] and any(x['sources'] == ['stig-risk-tracking'] for x in r['findings']))
expect('a reachable DAST finding and an underlying dependency in one application form an exposure path',
       f['CWE-79'].get('exposure_path') and jinja.get('exposure_path') and not f['CWE-601'].get('exposure_path'))

# AP-5.6.2: tiers from the VPMP and order from the enterprise ranking.
expect('a ticket keeps the tier the tiering job set', jinja['vpmp_tier'] == '14-day' and f['CVE-2028-1300']['vpmp_tier'] == '14-day')
expect('an unrated first-party finding in a public mission-critical application is tiered 3-day',
       f['CWE-601']['vpmp_tier'] == '3-day')
mine = [x['id'] for x in r['findings']]
theirs = [x['id'] for x in ranking.rank([{k: v for k, v in x.items() if k not in ('rank', 'rank_class', 'score', 'past_due', 'trend')} for x in r['findings']])]
expect('the order is exactly the enterprise ranking\'s order', mine == theirs)
expect('a host takes its criticality from the Assets export', f['CVE-2028-1300']['criticality'] == 'mission-essential' and f['CVE-2028-1300']['criticality_known'])
iac = next(x for x in r['findings'] if x['sources'] == ['iac'])
expect('a finding with no criticality on record takes the highest weight and is flagged',
       iac['criticality'] == 'mission-critical' and not iac['criticality_known'] and iac['owner'] == 'Platform Team')
expect('a POA&M-free finding names none, and each has an owner', all(x['owner'] != 'unassigned' for x in r['findings']))
kev_free = go(kev=set())
expect('the KEV catalog feeds the ranking\'s exploited class input', jinja['kev'] and not next(x for x in kev_free['findings'] if x['weakness'] == 'CVE-2028-4101')['kev'])

# AP-5.6.1: successive runs compared.
nodes = [n for n in load('gitlab-vulnerabilities.json') if n['reportType'] != 'DAST']
second = go(nodes=nodes, previous=r['findings'])
expect('the next run marks a fixed finding resolved and the rest persisting',
       [x['weakness'] for x in second['resolved']] == ['CWE-79'] and all(x['trend'] == 'persisting' for x in second['findings']))
expect('an identity survives across runs', {x['id'] for x in second['findings']} <= {x['id'] for x in r['findings']})
expect('the exposure path ends when its reachable half is fixed', not any(x.get('exposure_path') for x in second['findings']))

# Splunk events.
ev = aggregate.events(second)
expect('each run posts one event per open or resolved finding and one summary',
       len(ev) == len(second['findings']) + 1 + 1 and ev[-1]['kind'] == 'summary' and ev[0]['time'] == f'{ON}T06:00:00Z')

# SARIF input.
doc = {'runs': [{'tool': {'driver': {'name': 'Contrast', 'rules': [{'id': 'sql-injection', 'properties': {'tags': ['external/cwe/cwe-89']}}]}},
                 'results': [{'ruleId': 'sql-injection', 'level': 'error', 'message': {'text': 'SQL injection'},
                              'locations': [{'physicalLocation': {'artifactLocation': {'uri': 'app/db.py'}}}]}]}]}
s = aggregate.sarif(doc, 'kestrel/mt1/analyst-assistant')
expect('a SARIF log becomes a record with its CWE', s and s[0]['weakness'] == 'CWE-89' and s[0]['severity'] == 'High' and s[0]['sources'] == ['contrast'])

# collect.py's ticket parsing.
issue = {'key': 'VULN-777', 'fields': {'summary': '[Dependency-Track] [PORTFOLIO] [HIGH] New high vulnerability identified: CVE-2028-9999 in KJ-0000 1.0.0',
                                       'labels': ['vpmp-60-day', 'cvss-high'], 'created': '2028-10-01T00:00:00.000+0000', 'duedate': '2028-11-30',
                                       'status': {'statusCategory': {'key': 'new'}}}}
row = collect.ticket_row(issue, {'KJ-0000': ('analyst-assistant', 'Mission Team 1')})
expect('a Dependency-Track ticket maps to its application through the intake record',
       row['application'] == 'analyst-assistant' and row['cve'] == 'CVE-2028-9999' and row['source'] == 'dependency-track' and row['severity'] == 'High')

# AP-5.6.3: the reports come from the same run, and each cut is scoped.
tmp = tempfile.mkdtemp()
try:
    a, b = os.path.join(tmp, 'cur.json'), os.path.join(tmp, 'prev.json')
    json.dump(json.loads(json.dumps(second, default=str)), open(a, 'w', encoding='utf-8'))
    json.dump(json.loads(json.dumps(r, default=str)), open(b, 'w', encoding='utf-8'))
    report.main([a, b, '--out', os.path.join(tmp, 'out')])
    port = open(os.path.join(tmp, 'out', 'portfolio.md'), encoding='utf-8').read()
    expect('the portfolio report counts what the run counts', f"| Open findings | {len(second['findings'])} |" in port and '| Resolved since the previous report | 1 |' in port)
    expect('the portfolio report names no component or weakness', not any(x['component'] in port or x['weakness'] in port for x in second['findings']))
    team = open(os.path.join(tmp, 'out', 'team-mission-team-1.md'), encoding='utf-8').read()
    others = [x for x in second['findings'] if x['owner'] != 'Mission Team 1']
    expect('a team\'s cut lists its own findings and no other team\'s',
           'CVE-2028-4101' in team and not any(x['id'] in team for x in others))
finally:
    shutil.rmtree(tmp)

# The wiring: the dashboard, the Splunk source, the jobs, and the read-only accounts.
import yaml  # noqa: E402
y = lambda *p: yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))
dash = y('infra', 'splunk', 'dashboards', 'vulnerability-posture.yaml')
src = next((s for s in y('infra', 'splunk', 'sources.yaml')['sources'] if s['id'] == 'findings'), {})
tpl = y('infra', 'pipeline', 'templates', 'findings.gitlab-ci.yml')
dt_settings = y('infra', 'kubernetes', 'dependency-track', 'settings.yaml')
code = open(os.path.join(HERE, 'aggregate.py'), encoding='utf-8').read()
expect('the dashboard is limited to named readers and reads the findings run', dash.get('readers') and '*' not in dash['readers']
       and all('kestrel:finding' in p['search'] or 'kestrel_poam' in p['search'] for row in dash['rows'] for p in row))
expect('the queue panel sorts by the run\'s rank, not a score of its own', any('sort rank' in p['search'] for row in dash['rows'] for p in row))
expect('the Splunk source is registered for AP-5.6', src.get('outcome') == 'AP-5.6' and src.get('parser', {}).get('sourcetype') == 'kestrel:finding')
expect('the ranking is the enterprise model, with no weights of its own', 'ranking.rank(' in code and 'vpmp_tier_score' not in code and 'criticality_weight' not in code)
run_job, rep_job = tpl.get('findings-run', {}), tpl.get('findings-monthly-report', {})
expect('the run keeps a month and more of history and posts to Splunk',
       run_job.get('artifacts', {}).get('expire_in') == '400 days' and any('collect.py post' in s for s in run_job.get('script', [])))
expect('the monthly report delivers each team\'s cut from the same runs', any('report.py' in s for s in rep_job.get('script', []))
       and any('collect.py deliver' in s for s in rep_job.get('script', [])))
expect('the findings reader in Dependency-Track may only view',
       set(dt_settings['findings']['service_account']['permissions']) <= {'VIEW_PORTFOLIO', 'VIEW_VULNERABILITY'})

if failed:
    sys.exit(f'{len(failed)} failed: {failed}')
print(f"the findings run merges, closes, correlates, tiers, ranks, trends, and reports as designed, {len(r['findings'])} fixture findings")
