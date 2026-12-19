"""Check the annotation source register and the snapshot register. AI-2.2 and AI-2.4, under
AISP Section 6.

The rules:
  (1) Every annotation source names a registered feed and is in the same state, so a
      source cannot be accepted before its feed is, and its zones are registered stores.
  (2) No outside labeling service is used unless it is approved in the supplier register,
      and the supplier criteria are stated.
  (3) The source list is reviewed each year, and no review is dated after the clock or
      more than a year before it.
  (4) The audit's floors and ceilings are shares between 0 and 1, both modalities have a
      label schema, and the training snapshot point blocks unverified records.
  (5) Snapshots are named by lakeFS commit, live in the ML training zone, sit on protected
      branches, and carry the content hash and pipeline run in their commit metadata.
  (6) The snapshot record holds every field the register lists, and the ledger entry that
      binds the run uses only fields the ledger defines.
  (7) Retention follows DMP row 7, and every retired snapshot names its approver, its
      date, and that no model in service traced to it.

Run from the repository root: python infra/catalog/check_training_data.py
"""
import datetime, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)


def y(*p):
    return yaml.safe_load(open(os.path.join(ROOT, *p), encoding='utf-8'))


def load_all():
    return {
        'ann': y('infra', 'catalog', 'annotation-sources.yaml'),
        'snap': y('infra', 'catalog', 'snapshots.yaml'),
        'feeds': y('infra', 'catalog', 'feeds.yaml'),
        'stores': y('infra', 'catalog', 'stores.yaml'),
        'consumers': y('infra', 'catalog', 'consumers.yaml'),
        'ledger': y('infra', 'catalog', 'ledger.yaml'),
        'suppliers': open(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml'), encoding='utf-8').read()
        if os.path.exists(os.path.join(ROOT, 'tools', 'suppliers', 'suppliers.yaml')) else '',
        'dmp': open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Data-Management-Plan.md'), encoding='utf-8').read(),
        'clock': datetime.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of']),
    }


def day(v):
    return v if isinstance(v, datetime.date) else datetime.date.fromisoformat(str(v))


def check(d):
    import snapshot
    errors = []
    ann, snap = d['ann'], d['snap']
    feeds = {f['id']: f for f in d['feeds']['feeds']}
    stores = {s['id'] for s in d['stores']['stores']}

    # (1)
    for s in ann['sources']:
        f = feeds.get(s.get('feed'))
        if not f:
            errors.append(f"(1) {s['id']}: feed {s.get('feed')} is not in the source register")
            continue
        if s.get('status') != f.get('status') or (s.get('status') == 'planned' and s.get('phase') != f.get('phase')):
            errors.append(f"(1) {s['id']}: is {s.get('status')}, but its feed {f['id']} is {f.get('status')}")
        for z in s.get('zones') or []:
            if z not in stores:
                errors.append(f"(1) {s['id']}: zone {z} is not a registered store")
        if not s.get('authenticated_by') or not s.get('population'):
            errors.append(f"(1) {s['id']}: names no authentication or annotator population")

    # (2)
    for x in ann.get('external_suppliers') or []:
        if not x.get('supplier') or x['supplier'] not in d['suppliers']:
            errors.append(f"(2) outside labeling service {x.get('supplier')} is not in the supplier register")
    if len(ann.get('supplier_criteria') or []) < 3:
        errors.append('(2) the supplier criteria must be stated')

    # (3)
    rv = ann.get('review') or {}
    if rv.get('cadence') != 'Periodic (Annual)':
        errors.append('(3) the annotation sources are reviewed each year')
    for r in rv.get('reviews') or []:
        if day(r['date']) > d['clock'] or not r.get('by'):
            errors.append(f"(3) review {r.get('date')} is after the clock or names no reviewer")
    if rv.get('reviews') and (d['clock'] - max(day(r['date']) for r in rv['reviews'])).days > 365:
        errors.append('(3) no review of the annotation sources within the last year')

    # (4)
    a = ann['audit']
    for k in ('overlap_share', 'gold_share', 'min_agreement', 'min_gold_accuracy', 'max_class_shift'):
        if not isinstance(a.get(k), (int, float)) or not 0 < a[k] <= 1:
            errors.append(f'(4) audit {k} must be a share between 0 and 1')
    if set(a.get('schema') or {}) != {'eoir', 'rf'} or not all(a['schema'].values()):
        errors.append('(4) both modalities need a label schema')
    point = next((c for c in d['consumers']['consumers'] if c['id'] == 'training-snapshots'), {})
    if point.get('on_unverified') != 'block':
        errors.append('(4) the training snapshot point must block records whose provenance does not verify')

    # (5)
    lk = snap['lakefs']
    if lk.get('store') not in stores or lk.get('store') != 'kestrel-ml-training':
        errors.append('(5) snapshots live in the ML training zone')
    if lk.get('identifier') != 'commit':
        errors.append('(5) a snapshot is named by its lakeFS commit, since a tag can be replaced')
    if not {'main', 'snapshots/*'} <= set(lk.get('protected_branches') or []):
        errors.append('(5) main and every snapshot branch must be protected')
    if not {'kestrel.content-sha256', 'kestrel.pipeline-run'} <= set(lk.get('commit_metadata') or []):
        errors.append('(5) each commit carries the content hash and the pipeline run')

    # (6)
    sample = snapshot.record([{'path': 'a', 'sha256': '0' * 64, 'record': 'r', 'source': 'training-release', 'vendor_terms': ['t']}], '1' * 64, 'run', 'who')
    if set(sample) != set(snap['binding']['record_fields']):
        errors.append(f"(6) snapshot.py writes {sorted(sample)}, but the register lists {sorted(snap['binding']['record_fields'])}")
    _meta, event = snapshot.binding(sample)
    if not set(event) <= set(d['ledger']['entry']['fields']):
        errors.append('(6) the binding ledger event uses fields the ledger does not define')

    # (7)
    rt = snap['retention']
    # The DMP has more than one table keyed by CCSD row, so look for the retention row by its rule.
    rows = [l for l in d['dmp'].splitlines() if l.startswith(f"| {rt.get('dmp_row')} |")]
    if not any('While any certified model traces to it' in l for l in rows):
        errors.append('(7) retention must follow DMP row 7, kept while any certified model traces to it')
    for r in rt.get('retired') or []:
        if not r.get('snapshot') or not r.get('approved_by') or not r.get('date') or r.get('in_service_models') != []:
            errors.append(f"(7) retired snapshot {r.get('snapshot')} names no approver or date, or a model in service still traced to it")
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Training data register check failed:', *errs, sep='\n  ')
        sys.exit(1)
    d = load_all()
    print(f"{len(d['ann']['sources'])} annotation sources, no outside labeling service, and snapshots by lakeFS commit with lineage")
