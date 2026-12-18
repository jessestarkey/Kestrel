"""Export the tagged, current evidence set as OSCAL assessment results. AP-5.11.3, under
ASP Section 6 and tools/evidence/pipeline.yaml.

Each quarter, and on demand before an assessment, the Platform Team runs this against the
evidence repository. It writes one OSCAL 1.1.2 assessment results document with one
result for the period. Every current pipeline artifact and evidence record becomes an
observation, with a link to the artifact in the repository and properties naming its
activity, outcome, controls, freshness, and hash. The result's reviewed controls are
every control the Application focus area claims, and the freshness report's stale and
missing controls are carried as properties so assessors see the gaps.

The export records no findings. A finding is an assessor's judgment, and the SCA makes it
in the traceability artifact. The export only hands over what exists. It flows one way,
so a correction is made at the source and the next export carries it.

Usage: python tools/evidence/export.py OUT.json [--inventory LISTING.json] [--as-of DATE]
"""
import datetime as dt, json, os, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import freshness  # noqa: E402

NS = 'https://kestrel.mil/ns/oscal'
REPO = 'https://stkestrelevidenceva.blob.core.usgovcloudapi.net/evidence/'
RECORDS = 'https://github.com/jessestarkey/Kestrel/blob/main/'
ASSESSMENT_PLAN = 'https://github.com/jessestarkey/Kestrel/wiki/Continuous-Monitoring-Plan'
SEED = uuid.UUID('5b0e6a3c-6d0f-4c3e-9a51-3f4c2d7e8a10')


def oscal_id(control):
    """SC-7(4) becomes sc-7.4, the catalog's form."""
    return control.lower().replace('(', '.').replace(')', '')


def _uuid(*parts):
    """A stable UUID, so the same evidence keeps the same identifier across exports."""
    return str(uuid.uuid5(SEED, '|'.join(parts)))


def _props(pairs):
    return [{'name': k, 'value': str(v), 'ns': NS} for k, v in pairs if v not in (None, '')]


def build(artifacts, records, scope, cadence, ato, today):
    rep = freshness.report(artifacts, records, scope, cadence, ato, today)
    arts = [a for a in freshness.artifact_state(artifacts, today) if a['state'] == 'current']
    recs = [r for r in freshness.record_state(records, cadence, ato, today) if r['state'] == 'current']
    stamp = f'{today.isoformat()}T00:00:00Z'
    observations = []
    for a in arts:
        observations.append({
            'uuid': _uuid('artifact', a['path'], a.get('sha384', '')),
            'title': f"{a['type']} for {a['project']} {a['release']}",
            'description': f"The {a['type']} artifact the pipeline filed when it was produced.",
            'props': _props([('activity', a['activity']), ('outcome', a['outcome']), ('controls', a['controls']),
                             ('freshness', 'current'), ('sha384', a.get('sha384')), ('environment', a.get('environment'))]),
            'methods': ['TEST'],
            'types': ['control-objective'],
            'relevant-evidence': [{'href': REPO + a['path'], 'description': f"Filed {a['produced_at']} by {a.get('pipeline', 'the pipeline')}."}],
            'collected': a['produced_at'],
        })
    for r in recs:
        controls = ', '.join(r['controls']) or 'None'
        observations.append({
            'uuid': _uuid('record', r['record']),
            'title': f"Evidence record for {r['activity']}",
            'description': f"The evidence record for {r['activity']}, dated {r['date']}.",
            'props': _props([('activity', r['activity']), ('outcome', r['outcome']), ('controls', controls),
                             ('freshness', 'current'), ('cycle', r['cycle'])]),
            'methods': ['EXAMINE'],
            'types': ['control-objective'],
            'relevant-evidence': [{'href': RECORDS + r['record'], 'description': 'The record and its attachments, also filed in the evidence repository.'}],
            'collected': f"{r['date']}T00:00:00Z",
        })
    gaps = _props([('stale-control', c) for c in rep['controls']['stale']] + [('missing-control', c) for c in rep['controls']['missing']])
    result = {
        'uuid': _uuid('result', today.isoformat()),
        'title': f'KESTREL Application focus area evidence as of {today.isoformat()}',
        'description': 'The current, tagged evidence set. It records no findings, which the SCA makes in the traceability artifact.',
        'start': stamp,
        'end': stamp,
        'reviewed-controls': {'control-selections': [{'include-controls': [{'control-id': oscal_id(c)} for c in scope]}]},
    }
    if gaps:
        result['props'] = gaps
    if observations:
        result['observations'] = observations
    return {'assessment-results': {
        'uuid': _uuid('assessment-results', today.isoformat()),
        'metadata': {'title': 'KESTREL Evidence Export (Notional)', 'last-modified': stamp, 'version': today.isoformat(),
                     'oscal-version': '1.1.2'},
        'import-ap': {'href': ASSESSMENT_PLAN},
        'results': [result],
    }}


if __name__ == '__main__':
    argv = sys.argv[1:]
    if not argv or argv[0].startswith('--'):
        sys.exit(__doc__)
    clock = json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']
    today = dt.date.fromisoformat(argv[argv.index('--as-of') + 1] if '--as-of' in argv else clock)
    doc = build(freshness.inventory(argv), freshness.manifest(), freshness.scope(), freshness.conmon(), freshness.ato_date(), today)
    json.dump(doc, open(argv[0], 'w', encoding='utf-8'), indent=1)
    r = doc['assessment-results']['results'][0]
    print(f"{argv[0]}: {len(r.get('observations', []))} observations over {len(r['reviewed-controls']['control-selections'][0]['include-controls'])} controls")
