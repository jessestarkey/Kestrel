"""Prove the pipeline evidence tools do what ASP Section 6 says. AP-5.11.1 to AP-5.11.3.

check_pipeline.py must reject each broken register. collect.py must plan one tagged
artifact per job and refuse a pipeline missing a job. freshness.py must put each control
in the right state. export.py must write assessment results with no findings, which
NIST's OSCAL 1.1.2 schema accepts when jsonschema is installed, as in the oscal job.

Run from the repository root: python tools/evidence/test_pipeline.py
"""
import datetime as dt, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import collect, export, freshness  # noqa: E402

ORIG = open(os.path.join(HERE, 'pipeline.yaml'), encoding='utf-8').read().replace('\r\n', '\n')
TODAY = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'} {name}")
    if not ok:
        failed.append(name)


CASES = {
    'a type naming no SIP activity': ('    activity: AP-2.3.1\n', '    activity: AP-2.3.9\n'),
    'a file its template never writes': ('    file: hardening-image.json\n', '    file: hardening-report.json\n'),
    'two types on one job': ('    job: kics-iac-sast\n', '    job: semgrep-sast\n'),
    'a run type with no window': ('    activity: AP-5.3.1\n    runs: daily\n', '    activity: AP-5.3.1\n    runs: hourly\n'),
    'an annual window shorter than a year': ('  Periodic (Annual): 366\n', '  Periodic (Annual): 300\n'),
    'a grace period of two months': ('grace_days: 14\n', 'grace_days: 60\n'),
    'an export once a year': ('  cadence: Periodic (Quarterly)\n', '  cadence: Periodic (Annual)\n'),
}
with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, 'pipeline.yaml')
    for name, (old, new) in CASES.items():
        assert ORIG.count(old) == 1, f'{name}: the case no longer matches'
        open(path, 'w', encoding='utf-8').write(ORIG.replace(old, new))
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_pipeline.py'), path], capture_output=True, text=True)
        expect(f'the check rejects {name}', r.returncode != 0)

# Collection.
CLAIMS = collect.claims()
RUN = {'project': 'mt1/analyst-portal', 'release': 'v2.4.0', 'environment': 'production', 'pipeline': 'p/1', 'produced_at': '2028-08-01T10:00:00Z'}
RELEASE_JOBS = {t['job']: n for n, t in enumerate(collect.REG['types']) if t['runs'] == 'per-release'}
entries, missing = collect.plan(RELEASE_JOBS, 'per-release', RUN, CLAIMS)
expect('a release files one artifact per release type', not missing and len(entries) == len(RELEASE_JOBS))
sast = next(e for e in entries if e['meta']['type'] == 'sast')
expect('each artifact is tagged with its outcome and every control the outcome claims',
       sast['meta']['outcome'] == 'AP-2.3' and sast['meta']['controls'] == ', '.join(CLAIMS['AP-2.3']))
expect('the two SAST reports file to different places', len({e['path'] for e in entries}) == len(entries))
_, missing = collect.plan({k: v for k, v in RELEASE_JOBS.items() if k != 'asd-stig-scan'}, 'per-release', RUN, CLAIMS)
expect('a release pipeline missing a job is refused', missing == ['asd-stig-scan'])
daily, _ = collect.plan({'registry-source: [plat-prod]': 1, 'registry-source: [mt1-prod]': 2}, 'daily', RUN | {'release': '2028-08-01'}, CLAIMS)
expect("each cluster's runtime audit files under its own folder",
       sorted(e['path'] for e in daily) == ['pipeline/mt1/analyst-portal/2028-08-01/registry-source/mt1-prod/registry-source.json',
                                           'pipeline/mt1/analyst-portal/2028-08-01/registry-source/plat-prod/registry-source.json'])


# Freshness.
def art(entry, produced):
    return entry['meta'] | {'path': entry['path'], 'produced_at': produced, 'sha384': '0' * 96}


day = lambda n: (TODAY - dt.timedelta(days=n)).isoformat() + 'T02:00:00Z'
old = collect.plan(RELEASE_JOBS, 'per-release', RUN | {'release': 'v2.3.0'}, CLAIMS)[0]
arts = [art(e, day(40)) for e in old] + [art(e, day(5)) for e in entries]
states = {a['path']: a['state'] for a in freshness.artifact_state(arts, TODAY)}
expect('a newer release supersedes the older one', all(states[e['path']] == 'superseded' for e in old) and all(states[e['path']] == 'current' for e in entries))
stale = freshness.artifact_state([art(e, day(400)) for e in entries], TODAY)
expect('a release a year old is stale', all(a['state'] == 'stale' for a in stale))
expect('a runtime audit three days old is stale', [a['state'] for a in freshness.artifact_state([art(daily[0], day(3))], TODAY)] == ['stale'])
ATO = '2029-06-30'
rec = lambda a, d: {'record': f'evidence/{a}/README.md', 'activity': a, 'outcome': a.rsplit('.', 1)[0], 'controls': ['CA-7'], 'date': d, 'cycle': 'ATO assessment'}
cadence = {'XX-1.1.1': 'Periodic (Quarterly)', 'XX-1.1.2': 'Continuous'}
after = TODAY.replace(year=TODAY.year + 2)
r = {x['activity']: x['state'] for x in freshness.record_state([rec('XX-1.1.1', '2027-01-01'), rec('XX-1.1.2', '2027-01-01')], cadence, ATO, after)}
expect('a quarterly record with no cycle goes stale after its window', r == {'XX-1.1.1': 'stale', 'XX-1.1.2': 'current'})
r = freshness.record_state([rec('XX-1.1.1', '2027-01-01')], cadence, ATO, dt.date.fromisoformat(ATO))
expect('no record goes stale before the first ConMon cycle', r[0]['state'] == 'current')
scope = ['SA-11(1)', 'CA-7', 'SR-4']
rep = freshness.report([art(sast, day(400))], [rec('XX-1.1.2', '2027-01-01')], scope, cadence, ATO, TODAY)
expect('controls are current, stale, or missing', rep['controls'] == {'missing': ['SR-4'], 'stale': ['SA-11(1)'], 'current': ['CA-7']})

# Export.
doc = export.build(arts, [rec('XX-1.1.2', '2027-01-01')], scope + ['SR-6'], cadence, ATO, TODAY)
res = doc['assessment-results']['results'][0]
expect('the export has one observation per current artifact and record', len(res['observations']) == len(entries) + 1)
expect('the export records no findings', 'findings' not in res)
expect('the export carries the missing control', {'name': 'missing-control', 'value': 'SR-6', 'ns': export.NS} in res.get('props', []))
expect('controls use the catalog form', {'control-id': 'sa-11.1'} in res['reviewed-controls']['control-selections'][0]['include-controls'])
expect('the same evidence keeps its identifier', export.build(arts, [], scope, cadence, ATO, TODAY)['assessment-results']['results'][0]['observations'][0]['uuid'] == res['observations'][0]['uuid'])
try:
    import jsonschema  # noqa: F401
except ImportError:
    print('skipped the OSCAL schema check, since jsonschema is not installed here. The oscal job runs it.')
else:
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'ar.json')
        json.dump(doc, open(out, 'w', encoding='utf-8'))
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'oscal', 'validate.py'),
                            os.path.join(ROOT, 'tools', 'oscal', 'oscal_assessment-results_schema.json'), out], capture_output=True, text=True)
        expect("NIST's assessment results schema accepts the export", r.returncode == 0)
        if r.returncode:
            print(r.stdout)

if failed:
    sys.exit(f'{len(failed)} pipeline evidence cases failed')
print(f'{len(CASES)} broken registers rejected, and collection, freshness, and export behaved as ASP Section 6 says')
