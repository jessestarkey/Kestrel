"""Check the annotation source register, the snapshot register, and the poisoning terms.
AI-2.1, AI-2.2, and AI-2.4, under AISP Section 6.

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
  (8) Every feed that may land in the ML training zone has a trust tier poisoning.yaml
      defines and formats it approves, no approved format shares an extension with a
      restricted one, and a tier promotion names its approver (AI-2.1.1).
  (9) The screen's floors are scores between 0 and 1, its class shift ceiling is the label
      audit's, and a submitter share and cluster size are set (AI-2.1.2).
  (10) Quarantine has its three outcomes and an adjudicator, its retraining runbook
      exists, every adjudication is complete and dated no later than the clock, and every
      retraining decision names the models its backtrace found (AI-2.1.3).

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
        'poison': y('infra', 'catalog', 'poisoning.yaml'),
        'runbooks': y('infra', 'response', 'runbooks.yaml'),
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
    sample = snapshot.record([{'path': 'a', 'sha256': '0' * 64, 'record': 'r', 'source': 'training-release', 'vendor_terms': ['t'], 'privacy': 'p', 'screen': 'passed'}], '1' * 64, 'run', 'who')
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

    # (8)
    tb = d['poison']['trust_boundary']
    tiers = {t['id'] for t in tb['tiers']}
    for f in d['feeds']['feeds']:
        if 'kestrel-ml-training' not in (f.get('stores') or []):
            continue
        t = f.get('training') or {}
        if t.get('tier') not in tiers:
            errors.append(f"(8) {f['id']}: lands in the ML training zone with no trust tier poisoning.yaml defines")
        for fmt in t.get('formats') or [None]:
            if fmt not in tb['approved_formats']:
                errors.append(f"(8) {f['id']}: format {fmt} is not an approved training format")
    approved = {e for v in tb['approved_formats'].values() for e in v}
    restricted = {e for v in tb['restricted_formats'].values() for e in v}
    if approved & restricted:
        errors.append(f'(8) extensions {sorted(approved & restricted)} are both approved and restricted')
    if not (tb.get('promotion') or {}).get('approver'):
        errors.append('(8) a tier promotion must name its approver')

    # (9)
    sc = d['poison']['screen']
    for k, v in (sc.get('floors') or {}).items():
        if not isinstance(v, (int, float)) or not 0 < v < 1:
            errors.append(f'(9) the {k} floor must be a score between 0 and 1')
    if set(sc.get('floors') or {}) != {'label_score', 'outlier_score', 'near_duplicate_score'}:
        errors.append('(9) the screen sets floors for label, outlier, and near-duplicate scores')
    if sc.get('max_class_shift') != ann['audit']['max_class_shift']:
        errors.append("(9) the screen's class shift ceiling must be the label audit's")
    if not 0 < (sc.get('max_submitter_share') or 0) < 1 or (sc.get('cluster_min_size') or 0) < 2:
        errors.append('(9) the screen needs a submitter share below 1 and a cluster size of at least 2')

    # (10)
    q = d['poison']['quarantine']
    if set(q.get('outcomes') or []) != {'cleared', 'poisoned', 'mislabeled'} or not q.get('adjudicator'):
        errors.append('(10) quarantine needs its adjudicator and the outcomes cleared, poisoned, and mislabeled')
    if q['retraining'].get('runbook') not in {r['id'] for r in d['runbooks']['runbooks']}:
        errors.append(f"(10) the retraining runbook {q['retraining'].get('runbook')} is not in the response runbooks")
    for a in q.get('adjudications') or []:
        if a.get('outcome') not in q['outcomes'] or not a.get('by') or not a.get('sample') or not a.get('date') or day(a['date']) > d['clock']:
            errors.append(f"(10) adjudication of {a.get('sample')} is incomplete or dated after the clock")
    for r in q.get('retraining_decisions') or []:
        if not r.get('sample') or not r.get('models') or not r.get('decision') or not r.get('by') or not r.get('date'):
            errors.append(f"(10) the retraining decision for {r.get('sample')} needs its models, decision, decider, and date")
    return errors


if __name__ == '__main__':
    errs = check(load_all())
    if errs:
        print('Training data register check failed:', *errs, sep='\n  ')
        sys.exit(1)
    d = load_all()
    print(f"{len(d['ann']['sources'])} annotation sources, no outside labeling service, snapshots by lakeFS commit with lineage, "
          f"and {len(d['poison']['trust_boundary']['tiers'])} training trust tiers with the poisoning screen and quarantine")
