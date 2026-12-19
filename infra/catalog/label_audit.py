"""Audit an annotation batch before it may join a training snapshot. AI-2.2.1 and AI-2.2.2,
under infra/catalog/annotation-sources.yaml.

A batch is JSON: {"batch": id, "modality": "eoir" or "rf", "baseline": {class: share},
"items": [{"id", "gold" (optional), "annotations": [{"label", "source", "by",
"release_record" (IL6 only)}]}]}. The audit fails the batch when any of these holds:
  (1) an annotation comes from a source that is not registered and active, carries no
      authenticated identity, or, from the IL6 enclave, no release record
  (2) a label is outside the modality's schema
  (3) fewer items are double-labeled or seeded with gold answers than the register sets
  (4) annotators agree on the double-labeled items less often than the floor
  (5) an annotator scores below the floor on the gold items
  (6) the batch's class distribution moves from the baseline by more than the ceiling,
      measured as total variation distance, since a label-flipping attempt large enough to
      move a decision boundary also moves class balance
The report names every item to return for relabeling.

  python infra/catalog/label_audit.py BATCH.json [OUT.json]
Exits 1 when the batch is held.
"""
import collections, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'annotation-sources.yaml'), encoding='utf-8'))


def audit(batch, reg=REG):
    a, problems, relabel = reg['audit'], [], set()
    sources = {s['id']: s for s in reg['sources']}
    schema = set(a['schema'].get(batch.get('modality'), []))
    if not schema:
        return {'held': True, 'problems': [f"modality {batch.get('modality')} has no label schema"], 'relabel': []}
    items = batch.get('items') or []
    if not items:
        return {'held': True, 'problems': ['the batch holds no items'], 'relabel': []}
    counts = collections.Counter()
    pairs = agree = 0
    gold = collections.defaultdict(lambda: [0, 0])
    for it in items:
        anns = it.get('annotations') or []
        for an in anns:
            src = sources.get(an.get('source'))
            if not src or src.get('status') != 'active':
                problems.append(f"(1) {it['id']}: source {an.get('source')} is not a registered, active annotation source")
                relabel.add(it['id'])
            if not an.get('by'):
                problems.append(f"(1) {it['id']}: an annotation carries no authenticated identity")
                relabel.add(it['id'])
            if an.get('source') == 'il6-model-corrections' and not an.get('release_record'):
                problems.append(f"(1) {it['id']}: an IL6 correction names no release record")
                relabel.add(it['id'])
            if an.get('label') not in schema:
                problems.append(f"(2) {it['id']}: label {an.get('label')} is outside the {batch['modality']} schema")
                relabel.add(it['id'])
            else:
                counts[an['label']] += 1
            if it.get('gold') is not None and an.get('by'):
                gold[an['by']][1] += 1
                gold[an['by']][0] += an.get('label') == it['gold']
        labels = [an.get('label') for an in anns]
        for i in range(len(labels)):
            for j in range(i + 1, len(labels)):
                pairs += 1
                agree += labels[i] == labels[j]
                if labels[i] != labels[j]:
                    relabel.add(it['id'])
    n = len(items)
    overlap = sum(1 for it in items if len(it.get('annotations') or []) >= 2) / n
    seeded = sum(1 for it in items if it.get('gold') is not None) / n
    if overlap < a['overlap_share']:
        problems.append(f"(3) {overlap:.0%} of items are double-labeled, below {a['overlap_share']:.0%}")
    if seeded < a['gold_share']:
        problems.append(f"(3) {seeded:.0%} of items carry gold answers, below {a['gold_share']:.0%}")
    if pairs and agree / pairs < a['min_agreement']:
        problems.append(f"(4) annotators agree on {agree / pairs:.0%} of double-labeled items, below {a['min_agreement']:.0%}")
    for who, (right, total) in sorted(gold.items()):
        if total and right / total < a['min_gold_accuracy']:
            problems.append(f"(5) {who} labels {right / total:.0%} of gold items correctly, below {a['min_gold_accuracy']:.0%}")
            relabel |= {it['id'] for it in items if any(an.get('by') == who for an in it.get('annotations') or [])}
    total = sum(counts.values())
    base = batch.get('baseline') or {}
    if not base:
        problems.append('(6) the batch names no baseline class distribution')
    elif total:
        tvd = 0.5 * sum(abs(counts.get(c, 0) / total - base.get(c, 0)) for c in set(counts) | set(base))
        if tvd > a['max_class_shift']:
            problems.append(f"(6) the class distribution moved {tvd:.2f} from the baseline, above {a['max_class_shift']}")
    return {'batch': batch.get('batch'), 'held': bool(problems), 'problems': problems, 'relabel': sorted(relabel)}


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    report = audit(json.load(open(sys.argv[1], encoding='utf-8')))
    if len(sys.argv) == 3:
        json.dump(report, open(sys.argv[2], 'w', encoding='utf-8'), indent=1)
    if report['held']:
        print(f"Batch {report['batch']} is held, and {len(report['relabel'])} items go back for relabeling:", *report['problems'], sep='\n  ')
        sys.exit(1)
    print(f"Batch {report['batch']} passed its audit")
