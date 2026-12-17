"""Gather the release gate's inputs from the pipeline. AP-4.5.2.

Two scan jobs write a report under the same name, gl-sast-report.json, so downloading every
needed job's artifacts into one workspace would let one overwrite the other. This script
instead fetches each scan job's report by job name into reports/<job>.json, and writes the
keys of the findings dismissed in GitLab's vulnerability report to dismissed.json, in the
form release_gate.py matches. It reads the GitLab API with PIPELINE_GUARD_TOKEN, the
read_api group token the release runner already holds.

Usage: release_gate_inputs.py JOB:REPORT [JOB:REPORT ...]
Reads CI_API_V4_URL, CI_API_GRAPHQL_URL, CI_PROJECT_ID, CI_PROJECT_PATH, and CI_PIPELINE_ID.
"""
import json, os, sys, urllib.request

# GitLab's report types, and the scanner that tells IaC findings from other SAST findings.
TYPES = {'SAST': 'sast', 'DEPENDENCY_SCANNING': 'dependency', 'CONTAINER_SCANNING': 'container',
         'DAST': 'dast', 'API_FUZZING': 'api_fuzzing', 'SECRET_DETECTION': 'secrets'}
QUERY = '''query($path: ID!, $after: String) { project(fullPath: $path) {
  vulnerabilities(state: [DISMISSED], first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { reportType scanner { externalId } identifiers { externalType externalId }
      location { ... on VulnerabilityLocationSast { file } ... on VulnerabilityLocationDependencyScanning { file }
        ... on VulnerabilityLocationContainerScanning { image } ... on VulnerabilityLocationDast { hostname path }
        ... on VulnerabilityLocationSecretDetection { file } } } } } }'''


def keys(nodes):
    """Each dismissed finding's key, built the way release_gate.key builds it from a report."""
    out = []
    for n in nodes:
        t = TYPES.get(n.get('reportType'))
        if t is None:
            continue
        if t == 'sast' and (n.get('scanner') or {}).get('externalId') == 'kics':
            t = 'iac'
        ids = n.get('identifiers') or [{}]
        ident = next((i['externalId'] for i in ids if i.get('externalType') == 'cve'), ids[0].get('externalId'))
        loc = n.get('location') or {}
        where = loc.get('file') or loc.get('image') or ((loc.get('hostname') or '') + (loc.get('path') or '')) or '-'
        out.append(f'{t}|{ident}|{where}')
    return sorted(set(out))


def call(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={'PRIVATE-TOKEN': os.environ['PIPELINE_GUARD_TOKEN'], 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main(pairs):
    api, project, pipeline = os.environ['CI_API_V4_URL'], os.environ['CI_PROJECT_ID'], os.environ['CI_PIPELINE_ID']
    jobs = {j['name']: j['id'] for j in json.loads(call(f'{api}/projects/{project}/pipelines/{pipeline}/jobs?per_page=100'))}
    os.makedirs('reports', exist_ok=True)
    for pair in pairs:
        job, report = pair.split(':', 1)
        if job not in jobs:
            sys.exit(f'{job} is not a job in this pipeline, so its report cannot reach the gate')
        open(os.path.join('reports', f'{job}.json'), 'wb').write(call(f'{api}/projects/{project}/jobs/{jobs[job]}/artifacts/{report}'))
    nodes, after = [], None
    while True:
        page = json.loads(call(os.environ['CI_API_GRAPHQL_URL'], {'query': QUERY, 'variables': {'path': os.environ['CI_PROJECT_PATH'], 'after': after}}))
        v = page['data']['project']['vulnerabilities']
        nodes += v['nodes']
        if not v['pageInfo']['hasNextPage']:
            break
        after = v['pageInfo']['endCursor']
    json.dump(keys(nodes), open('dismissed.json', 'w', encoding='utf-8'), indent=1)
    print(f'Fetched {len(pairs)} reports and {len(nodes)} dismissed findings')


if __name__ == '__main__':
    main(sys.argv[1:])
