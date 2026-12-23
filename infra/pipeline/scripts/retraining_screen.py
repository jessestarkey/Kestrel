"""Screen an accumulated retraining set against the training distribution of the model it
would retrain, and hold what it flags. AI-7.2.2, under the poisoning_screen section of
infra/pipeline/retraining.yaml.

The screen looks for three signatures:
  (1) movement: a class's share moved past max_class_shift from the training profile, or a
      numeric feature's population stability index over the profile's deciles passed
      max_psi. The records in the classes and deciles that grew are held.
  (2) clusters: near-duplicate sets and one submitter dominating a class, judged by the
      poisoning screen itself (infra/catalog/poison_screen.py), which this calls.
  (3) label-conditional anomalies: a record more than label_sigma standard deviations from
      its own label's training mean on any numeric feature.
The result has the poisoning screen's form, so poison_screen.py mark holds every flagged
record out of the cycle until the quarantine's adjudicator decides it.

  python retraining_screen.py PROFILE.json SET.json ISSUES.json --out RESULT.json
  python retraining_screen.py profile MODEL VERSION SNAPSHOT RECORDS.json --out PROFILE.json

The profile command writes the training profile once, when a model version is certified,
from the feature records of the snapshot it was fitted on, and the profile is kept with
that snapshot's record.

PROFILE is the training profile recorded with the snapshot the deployed model was fitted
on: {"model", "model_version", "snapshot", "classes": {label: share},
"features": {name: {"edges": [9 decile edges], "by_label": {label: {"mean", "std"}}}}}.
SET is {"id", "model", "model_version", "records": [{"id", "sha256", "label",
"submitted_by", "features": {name: value}}]}, holding only records retraining_validate.py
admitted. ISSUES is cleanlab Datalab's get_issues() as JSON records, one per record.
Exits 1 when anything is held. Genuine drift gives the same signal as poisoning, so a held
set is adjudicated with the model's drift finding, never released on the screen's word.
"""
import bisect, collections, json, math, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, 'infra', 'catalog'))
import poison_screen  # noqa: E402

REG = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'retraining.yaml'), encoding='utf-8'))
EPS = 1e-4


def psi(actual, expected):
    return sum((a - e) * math.log(max(a, EPS) / max(e, EPS)) for a, e in zip(actual, expected))


def profile(model, version, snapshot, records):
    """Each class's share, and each numeric feature's decile edges and per-label spread."""
    n = max(len(records), 1)
    classes = collections.Counter(r.get('label') for r in records)
    features = {}
    names = sorted({k for r in records for k, v in (r.get('features') or {}).items() if isinstance(v, (int, float))})
    for name in names:
        vals = sorted(r['features'][name] for r in records if isinstance((r.get('features') or {}).get(name), (int, float)))
        edges = [vals[min(len(vals) - 1, int(len(vals) * q / 10))] for q in range(1, 10)]
        by_label = {}
        for label in classes:
            xs = [r['features'][name] for r in records if r.get('label') == label and isinstance((r.get('features') or {}).get(name), (int, float))]
            if xs:
                mean = sum(xs) / len(xs)
                by_label[label] = {'mean': mean, 'std': math.sqrt(sum((x - mean) ** 2 for x in xs) / len(xs))}
        features[name] = {'edges': edges, 'by_label': by_label}
    return {'model': model, 'model_version': version, 'snapshot': snapshot,
            'classes': {k: v / n for k, v in classes.items()}, 'features': features}


def screen(profile, rset, issues, reg=REG):
    cfg = reg['poisoning_screen']
    records = rset.get('records') or []
    problems = []
    if (rset.get('model'), rset.get('model_version')) != (profile.get('model'), profile.get('model_version')):
        problems.append(f"the set is for {rset.get('model')} {rset.get('model_version')}, but the profile is "
                        f"{profile.get('model')} {profile.get('model_version')}, so the set is held whole")
    # (2) The poisoning screen's own clusters, submitter shares, and cleanlab floors. The
    # set holds only records content validation admitted, which stands in for its suite.
    corpus = {'id': rset.get('id'), 'baseline': profile.get('classes') or {},
              'samples': [dict(r, new=True) for r in records]}
    base = poison_screen.decide(corpus, issues, {'success': True})
    reasons = collections.defaultdict(list)
    for f in base['flagged']:
        reasons[f['id']] += f['reasons']
    problems += base['corpus_problems']
    movement = {}
    n = max(len(records), 1)
    # (1) Class shares.
    counts = collections.Counter(r.get('label') for r in records)
    for label in sorted(set(counts) | set(profile.get('classes') or {})):
        was, now = (profile.get('classes') or {}).get(label, 0.0), counts.get(label, 0) / n
        if now - was > cfg['max_class_shift']:
            movement[f'class {label}'] = round(now - was, 3)
            for r in records:
                if r.get('label') == label:
                    reasons[r['id']].append(f'class {label} grew from {was:.2f} to {now:.2f} of the set')
    # (1) Feature deciles.
    for name, spec in sorted((profile.get('features') or {}).items()):
        edges = spec['edges']
        expected = [1 / (len(edges) + 1)] * (len(edges) + 1)
        bins = collections.defaultdict(list)
        for r in records:
            v = (r.get('features') or {}).get(name)
            if isinstance(v, (int, float)):
                bins[bisect.bisect_right(edges, v)].append(r['id'])
        total = sum(len(v) for v in bins.values()) or 1
        actual = [len(bins[i]) / total for i in range(len(expected))]
        score = psi(actual, expected)
        if score > cfg['max_psi']:
            movement[f'feature {name}'] = round(score, 3)
            for i, share in enumerate(actual):
                if share >= 2 * expected[i]:
                    for rid in bins[i]:
                        reasons[rid].append(f'{name} decile {i + 1} holds {share:.2f} of the set against {expected[i]:.2f} in training (PSI {score:.2f})')
    # (3) Unusual for its own label.
    k = cfg['label_sigma']
    for r in records:
        for name, spec in (profile.get('features') or {}).items():
            st = (spec.get('by_label') or {}).get(r.get('label'))
            v = (r.get('features') or {}).get(name)
            if st and isinstance(v, (int, float)) and st['std'] > 0 and abs(v - st['mean']) / st['std'] > k:
                reasons[r['id']].append(f"{name} {v} is more than {k} standard deviations from {r.get('label')}'s training mean")
    flagged = [{'id': rid, 'reasons': sorted(set(v))} for rid, v in sorted(reasons.items())]
    return {'corpus': rset.get('id'), 'status': 'held' if flagged or problems else 'passed',
            'corpus_problems': problems, 'flagged': flagged, 'movement': movement,
            'adjudicated_with': cfg['adjudicated_with']}


def main(argv):
    if argv[:1] == ['profile'] and len(argv) == 7 and argv[5] == '--out':
        out = profile(argv[1], argv[2], argv[3], json.load(open(argv[4], encoding='utf-8')))
        json.dump(out, open(argv[6], 'w', encoding='utf-8'), indent=1)
        print(f"profile of {argv[1]} {argv[2]} from {argv[3]}: {len(out['classes'])} classes, {len(out['features'])} features")
        return 0
    if len(argv) != 5 or argv[3] != '--out':
        sys.exit(__doc__)
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    r = screen(load(argv[0]), load(argv[1]), load(argv[2]))
    json.dump(r, open(argv[4], 'w', encoding='utf-8'), indent=1)
    if r['status'] == 'held':
        print(f"Retraining set {r['corpus']} is held: {len(r['flagged'])} flagged record(s)", *r['corpus_problems'],
              *[f'{k} moved by {v}' for k, v in r['movement'].items()], sep='\n  ', file=sys.stderr)
        return 1
    print(f"Retraining set {r['corpus']} passed the screen")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
