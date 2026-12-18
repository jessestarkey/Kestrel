"""Prove lineage_report.py raises each staleness alert, from KESTREL's own lineage records.

Run from the repository root: python infra/pipeline/scripts/test_lineage_report.py
"""
import datetime as dt, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
INFRA = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import base_lineage as bl  # noqa: E402
import lineage_report as lr  # noqa: E402

IMAGE = 'artifactory.kestrel.mil/platform/vpmp-tiering@sha256:' + 'a' * 64
CF = os.path.join(INFRA, 'images', 'containers', 'vpmp-tiering', 'Containerfile')
AGE = lr.staleness()
EOL = bl.end_of_life()
rec = bl.lineage(CF, IMAGE, today=dt.date(2028, 9, 1))
BASE = rec['base']
TODAY = dt.date(2028, 9, 1)
FRESH = str(TODAY - dt.timedelta(days=AGE - 5))
OLD = str(TODAY - dt.timedelta(days=AGE + 5))
NEWER = 'sha256:' + 'e' * 64
RECORDS = [{'owner': 'Platform Team', 'lineage': rec}]
failed = []


def alerts(current, today=TODAY, eol=EOL):
    return {a['alert'] for a in lr.judge(RECORDS, current, today, AGE, eol)[1]}


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'}: {name}")
    if not ok:
        failed.append(name)


cur = {BASE['name']: {'digest': BASE['digest'], 'published': {BASE['digest']: FRESH}}}
expect('a current, recent base raises nothing', alerts(cur) == set())
expect('a base with a newer digest is superseded',
       alerts({BASE['name']: {'digest': NEWER, 'published': {BASE['digest']: FRESH, NEWER: str(TODAY)}}}) == {'superseded'})
expect('a base older than the threshold is aged', alerts({BASE['name']: {'digest': BASE['digest'], 'published': {BASE['digest']: OLD}}}) == {'aged'})
expect('a base with no known publication date counts as aged', alerts({BASE['name']: {'digest': BASE['digest'], 'published': {}}}) == {'aged'})
eol = dict(EOL, **{BASE['name']: TODAY})
expect('a base at its end of life is flagged', 'end-of-life' in alerts(cur, eol=eol))
rows, al = lr.judge(RECORDS, {BASE['name']: {'digest': NEWER, 'published': {BASE['digest']: FRESH}}}, TODAY, AGE, EOL)
expect('each alert names the owning team', al and all(a['owner'] == 'Platform Team' for a in al))
expect('the report lists the image and its base', BASE['name'] in lr.markdown(rows, TODAY, AGE))

# The inputs the job gathers.
import base64, json  # noqa: E402
import lineage_inputs as li  # noqa: E402
env = json.dumps({'payload': base64.b64encode(json.dumps({'predicateType': li.TYPE, 'predicate': rec}).encode()).decode()})
expect('the lineage predicate is read back from Cosign output', li.predicate('\n' + env + '\n') == rec)
pods = [{'metadata': {'namespace': 'vpmp'}, 'status': {'containerStatuses': [{'imageID': IMAGE}, {'imageID': 'mcr.microsoft.com/x@sha256:' + 'b' * 64}]}}]
expect('only KESTREL-built images are read, with their team', li.built_images(pods, {'vpmp': {'kestrel.mil/team': 'platform'}}) == {IMAGE: 'platform'})
expect('a remote base is queried in its cache repository',
       '"repo":"ironbank-cache"' in li.aql('artifactory.kestrel.mil/ironbank/ironbank/redhat/ubi/ubi9-minimal'))
expect('a KESTREL base is queried in the local repository', '"repo":"platform"' in li.aql(BASE['name']))
c = li.current(BASE['name'], [{'created': '2028-08-01T00:00:00Z', 'sha256': 'b' * 64}, {'created': '2028-08-20T00:00:00Z', 'sha256': 'c' * 64}])
expect('the newest manifest is the current digest', c['digest'] == 'sha256:' + 'c' * 64 and c['published']['sha256:' + 'b' * 64] == '2028-08-01')

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('every lineage report case passed')
