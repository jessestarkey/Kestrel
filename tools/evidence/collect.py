"""File the pipeline's evidence artifacts as they are produced. AP-5.11.1, under ASP Section 6
and tools/evidence/pipeline.yaml.

The evidence collection job runs on the protected release runner, at the end of each
release pipeline and after each night's runtime audit. It lists the pipeline's jobs,
fetches each artifact pipeline.yaml names from the job that wrote it, and writes it to
the program evidence repository under pipeline/<project>/<release>/<type>/<file>. A
matrix job's instances each file their own copy, under a folder named for the instance.
The blob metadata tags each artifact with:
  type, activity, outcome    from pipeline.yaml
  controls                   every control the outcome claims in the SADD's control coverage
  project, release, environment, pipeline, produced_at    from the pipeline run
  sha384                     the hash of the bytes written
A pipeline missing a job its run type needs fails the collection, so a release never
ships with a gap in its evidence. Filing goes through file.py's workload identity sign-in,
and the repository's locked retention keeps each artifact unchanged.

Run on the release runner:
  python3.12 tools/evidence/collect.py --runs per-release|daily [--dry-run JOBS.json]
With --dry-run, JOBS.json stands in for the pipeline's job list, and nothing is fetched.
"""
import datetime as dt, hashlib, json, os, re, sys, urllib.parse, urllib.request

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
REG = yaml.safe_load(open(os.path.join(HERE, 'pipeline.yaml'), encoding='utf-8'))


def claims():
    """Each outcome's claimed controls, from the SADD's control coverage table."""
    out = {}
    for line in open(os.path.join(ROOT, 'docs', '03-sadd', 'control-coverage.md'), encoding='utf-8'):
        m = re.match(r'\| ([A-Z]{2}-\d+(?:\(\d+\))?) \| (?:Full|Partial) \| ([^|]+) \|', line)
        if m:
            for o in m[2].split(','):
                out.setdefault(o.strip(), []).append(m[1])
    return out


def conmon():
    """Each activity's ConMon Activity value, from the generated SADD."""
    out = {}
    for f in sorted(os.listdir(os.path.join(ROOT, 'docs', '03-sadd'))):
        current = None
        for line in open(os.path.join(ROOT, 'docs', '03-sadd', f), encoding='utf-8'):
            m = re.match(r'- \*\*([A-Z]{2}-\d+\.\d+\.\d+): ', line)
            if m:
                current = m[1]
            m = re.match(r'\s+- \*\*ConMon Activity:\*\* (.+)', line)
            if m and current:
                out[current] = m[1].strip()
    return out


def plan(jobs, runs, run, outcome_controls):
    """What to file: one entry per artifact and job instance. jobs maps each job name to its ID.
    run holds project, release, environment, pipeline, and produced_at. Returns (entries, missing)."""
    entries, missing = [], []
    for t in [t for t in REG['types'] if t['runs'] == runs]:
        found = sorted(n for n in jobs if n == t['job'] or n.startswith(t['job'] + ': '))
        if not found:
            missing.append(t['job'])
        for name in found:
            instance = name[len(t['job']):].strip(': []').replace(', ', '-')
            folder = f"pipeline/{run['project']}/{run['release']}/{t['id']}" + (f'/{instance}' if instance else '')
            outcome = '.'.join(t['activity'].split('.')[:2])
            entries.append({'job': name, 'job_id': jobs[name], 'file': t['file'],
                            'path': f"{folder}/{os.path.basename(t['file'])}",
                            'meta': {'type': t['id'], 'activity': t['activity'], 'outcome': outcome,
                                     'controls': ', '.join(outcome_controls.get(outcome, [])) or 'None',
                                     'runs': runs, **run}})
    return entries, missing


def _gitlab(url):
    req = urllib.request.Request(url, headers={'PRIVATE-TOKEN': os.environ['PIPELINE_GUARD_TOKEN']})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def _put(path, data, meta, bearer):
    import file as filing
    headers = {'Authorization': f'Bearer {bearer}', 'x-ms-version': filing.API_VERSION, 'x-ms-blob-type': 'BlockBlob',
               'Content-Length': str(len(data))} | {f'x-ms-meta-{k}': str(v) for k, v in meta.items()}
    url = f'{filing.ACCOUNT}/{filing.CONTAINER}/{urllib.parse.quote(path)}'
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method='PUT', headers=headers)) as r:
        return r.headers.get('x-ms-version-id')


def list_pipeline():
    """Every artifact under pipeline/ in the evidence repository, with its metadata."""
    import xml.etree.ElementTree as ET
    import file as filing
    bearer, marker, out = filing.token(), '', []
    while True:
        url = (f'{filing.ACCOUNT}/{filing.CONTAINER}?restype=container&comp=list&prefix=pipeline/&include=metadata'
               + (f'&marker={urllib.parse.quote(marker)}' if marker else ''))
        req = urllib.request.Request(url, headers={'Authorization': f'Bearer {bearer}', 'x-ms-version': filing.API_VERSION})
        with urllib.request.urlopen(req, timeout=60) as r:
            root = ET.fromstring(r.read())
        for b in root.iter('Blob'):
            md = b.find('Metadata')
            meta = {m.tag.lower(): m.text or '' for m in (list(md) if md is not None else [])}
            out.append(meta | {'path': b.findtext('Name')})
        marker = root.findtext('NextMarker') or ''
        if not marker:
            return out


def main(argv):
    runs = argv[argv.index('--runs') + 1]
    dry = argv[argv.index('--dry-run') + 1] if '--dry-run' in argv else None
    env = os.environ
    run = {'project': env.get('CI_PROJECT_PATH', 'dry-run/project'),
           'release': env.get('CI_COMMIT_TAG') or dt.date.today().isoformat(),
           'environment': env.get('EVIDENCE_ENVIRONMENT', 'production'),
           'pipeline': env.get('CI_PIPELINE_URL', 'dry-run'),
           'produced_at': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    if dry:
        jobs = json.load(open(dry, encoding='utf-8'))
    else:
        api, project, pipeline = env['CI_API_V4_URL'], env['CI_PROJECT_ID'], env['CI_PIPELINE_ID']
        jobs = {j['name']: j['id'] for j in json.loads(_gitlab(f'{api}/projects/{project}/pipelines/{pipeline}/jobs?per_page=100'))}
    entries, missing = plan(jobs, runs, run, claims())
    if missing:
        sys.exit(f"This pipeline has no {', '.join(missing)} job, so its evidence would have a gap. Nothing is filed.")
    bearer = None
    for e in entries:
        if dry:
            print(f"would file {e['path']} from {e['job']}: {'; '.join(f'{k}={v}' for k, v in e['meta'].items())}")
            continue
        import file as filing
        bearer = bearer or filing.token()
        data = _gitlab(f"{api}/projects/{project}/jobs/{e['job_id']}/artifacts/{e['file']}")
        meta = e['meta'] | {'sha384': hashlib.sha384(data).hexdigest()}
        print(f"filed {e['path']} as version {_put(e['path'], data, meta, bearer)}")
    print(f"{len(entries)} pipeline evidence artifacts {'to file' if dry else 'filed'}")


if __name__ == '__main__':
    main(sys.argv[1:])
