"""Register a certified model version in the model inventory. AI-6.7.1.

Certification to Field's gate runs this as its last step, and the gate passes only when
it succeeds, so no model version is certified without a record. It reads the model's
record from Jira Service Management Assets and refuses unless the record exists, is not
retired or merely proposed, and carries the enrichment AI-6.7.2 requires. It then appends
one version entry, with these fields:

  version             the version label the certification names
  artifact            the model in Artifactory's model registry, by digest
  run_id              the training run behind it, which names its definition and AI-BOM
  snapshots           the lakeFS snapshot commits the run read (Dataset Lineage)
  definition_sha384   the signed definition the run used
  serving_config      the serving configuration certified with it, by kind, path, and
                      SHA-256, since a different prompt or tool set is a different system
  environments        where it may serve: cloud, edge, or both
  use_cases           the use cases certified on it, each of which passed its own
                      acceptance testing
  aircraft            the tail numbers carrying it, for an edge version
  certification       the certification record's identifier
  card_sha256         the digest of the model card the PMO ISSE accepted for this version,
                      for a first-party model (AI-6.2.2), so a later edit to the card shows
  conditions          each caveat the PMO ISSE attached to that acceptance, as a condition
                      on the record
  release_score       the release score record that promoted it (AI-6.5.2), with its
                      per-use-case scores, its inputs' digest, and its results, which the
                      next version's regression check reads as its baseline (AI-6.5.3)
  optimization        the optimization event behind an optimized version (AI-6.8.4), by
                      its ID in tools/ai/optimization.yaml, with its technique and source
  registered          the date of registration

The record links to the registry entry rather than standing in for it. A later use case is
added to a version only through another certification of that use case.

Usage, from the certification gate:
  python register_model.py KEY CERTIFICATION.json
with JIRA_URL and JIRA_TOKEN as register_release.py uses them. Assets REST is called as
register_release.py documents, with the same confirmations owed on the instance [CONFIRM].
"""
import datetime as dt, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import register_release as rr  # noqa: E402

ARTIFACT = re.compile(r'^artifactory\.kestrel\.mil/ml-models/[\w./-]+@sha256:[0-9a-f]{64}$')
SNAPSHOT = re.compile(r'^[0-9a-f]{64}$')
SHA384 = re.compile(r'^[0-9a-f]{96}$')
SHA256 = re.compile(r'^[0-9a-f]{64}$')
CERT = re.compile(r'^CERT-\d{4}-\d{3}$')
OPT = re.compile(r'^OPT-\d{4}-\d{3}$')
TAIL = re.compile(r'^[A-Z0-9-]{2,16}$')
ENVIRONMENTS = {'cloud', 'edge'}
SERVING_KINDS = {'kserve-inferenceservice', 'offline-package', 'prompt-and-tools'}
ENRICHMENT = ('accountable_owner', 'mission_criticality', 'classification_corpus', 'classification_inference', 'publisher')


def decide(record, cert, today):
    """Return the version entry and the record's new use case list, or raise ValueError."""
    if record is None:
        raise ValueError('the model has no Assets record, so intake never opened one')
    life = record.get('lifecycle')
    if life in ('proposed', 'retired'):
        raise ValueError(f"{record.get('assets')} is {life}, so it cannot be registered")
    missing = [k for k in ENRICHMENT if not record.get(k)]
    if missing:
        raise ValueError(f"{record.get('assets')} lacks {', '.join(missing)}, which enrichment must set first")
    v = {k: cert.get(k) for k in ('version', 'artifact', 'run_id', 'snapshots', 'definition_sha384', 'serving_config',
                                   'environments', 'use_cases', 'aircraft', 'certification', 'card_sha256', 'conditions',
                                   'release_score', 'optimization')}
    for k in ('version', 'artifact', 'run_id', 'snapshots', 'definition_sha384', 'serving_config', 'environments', 'use_cases', 'certification'):
        if not v.get(k):
            raise ValueError(f'the certification does not give {k}')
    if not ARTIFACT.match(v['artifact']):
        raise ValueError(f"the model must be in the model registry, by digest: {v['artifact']}")
    if not all(SNAPSHOT.match(str(s)) for s in v['snapshots']):
        raise ValueError('each snapshot must be a lakeFS commit ID')
    if not SHA384.match(str(v['definition_sha384'])):
        raise ValueError('the definition digest must be SHA-384')
    sc = v['serving_config']
    if not isinstance(sc, dict) or sc.get('kind') not in SERVING_KINDS or not sc.get('path') or not SHA256.match(str(sc.get('sha256', ''))):
        raise ValueError('the serving configuration needs its kind, path, and SHA-256')
    if not set(v['environments']) <= ENVIRONMENTS:
        raise ValueError(f"environments must be among {sorted(ENVIRONMENTS)}")
    unknown = set(v['use_cases']) - set(record.get('use_cases') or [])
    if unknown:
        raise ValueError(f"{', '.join(sorted(unknown))} is not a use case of {record.get('assets')}")
    unpassed = set(v['use_cases']) - set(cert.get('acceptance_passed') or [])
    if unpassed:
        raise ValueError(f"{', '.join(sorted(unpassed))} has not passed its own acceptance testing")
    if 'edge' in v['environments']:
        if not v.get('aircraft') or not all(TAIL.match(t) for t in v['aircraft']):
            raise ValueError('an edge version names the tail numbers carrying it')
    elif v.get('aircraft'):
        raise ValueError('only an edge version is carried by aircraft')
    if not CERT.match(str(v['certification'])):
        raise ValueError('the certification record must be CERT-YYYY-NNN')
    # AI-6.2.2. A first-party model is certified only with an accepted card bound to it.
    if record.get('origin') == 'first-party' and not SHA256.match(str(v.get('card_sha256') or '')):
        raise ValueError('a first-party model needs the digest of its accepted model card')
    if not isinstance(v.get('conditions') or [], list):
        raise ValueError('the card acceptance conditions must be a list')
    v['conditions'] = v.get('conditions') or []
    # AI-6.5.2. Only a candidate the release score promoted is registered, and admission
    # loads only registered versions, so a blocked or referred candidate never serves.
    rs = v.get('release_score') or {}
    if rs.get('decision') != 'promote' or not SHA256.match(str(rs.get('inputs_sha256', ''))) or not isinstance(rs.get('results'), dict):
        raise ValueError('the release score did not promote this candidate, or its record lacks its inputs digest and results')
    # AI-6.8.2. An optimized artifact is a new version that took full Certification to Field.
    opt = v.get('optimization')
    if opt is not None and (not OPT.match(str(opt.get('id', ''))) or not opt.get('technique') or not opt.get('source_version')
                            or rs.get('path') == 'envelope'):
        raise ValueError('an optimized version names its optimization event, technique, and source version, and never takes the fast path')
    if any(x.get('version') == v['version'] for x in record.get('versions') or []):
        raise ValueError(f"version {v['version']} is already registered")
    v['aircraft'] = v.get('aircraft') or []
    v['registered'] = today.isoformat()
    return v


def main(key, cert_path):
    base, token = os.environ['JIRA_URL'].rstrip('/'), os.environ['JIRA_TOKEN']
    try:
        obj = rr._call('GET', f'{base}/rest/assets/1.0/object/{key}', token)
    except rr.urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        obj = None
    record = None
    if obj:
        record = {'assets': obj.get('objectKey')}
        for a in obj.get('attributes', []):
            vals = [x.get('value') for x in a.get('objectAttributeValues') or []]
            name = a['objectTypeAttribute']['name']
            record[name] = json.loads(vals[0]) if name in ('versions', 'use_cases') and vals else (vals[0] if vals else None)
    cert = json.load(open(cert_path, encoding='utf-8'))
    try:
        entry = decide(record, cert, dt.date.today())
    except ValueError as e:
        sys.exit(f'registration refused, so certification does not pass: {e}')
    writes = {'versions': json.dumps((record.get('versions') or []) + [entry]), 'lifecycle': 'fielded'}
    type_id = obj['objectType']['id']
    ids = {a['name']: a['id'] for a in rr._call('GET', f'{base}/rest/assets/1.0/objecttype/{type_id}/attributes', token)}
    attrs = [{'objectTypeAttributeId': ids[k], 'objectAttributeValues': [{'value': v}]} for k, v in writes.items()]
    rr._call('PUT', f"{base}/rest/assets/1.0/object/{obj['id']}", token, {'objectTypeId': type_id, 'attributes': attrs})
    print(f"{key} {entry['version']} registered as {entry['artifact']}, certified for {', '.join(entry['use_cases'])}")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: python register_model.py KEY CERTIFICATION.json')
    main(sys.argv[1], sys.argv[2])
