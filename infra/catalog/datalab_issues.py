"""Run cleanlab's Datalab over a candidate corpus and write its per-sample issues as JSON
for poison_screen.py. AI-2.1.2, under infra/catalog/poisoning.yaml.

  python infra/catalog/datalab_issues.py CORPUS FEATURES PRED_PROBS OUT

CORPUS is the candidate listing poison_screen.py reads. FEATURES holds one embedding per
sample, in CORPUS order, from the reference model the corpus is screened against.
PRED_PROBS holds out-of-sample class probabilities in the same order, with columns sorted
by class name, as Datalab requires. Datalab keeps its results on the object, so the
script writes get_issues() as one JSON record per sample. Quality scores lie between 0
and 1, and a lower score is a worse issue (cleanlab's Datalab documentation).
"""
import json, sys


def main(argv):
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    import numpy as np
    from cleanlab import Datalab
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    corpus = load(argv[0])
    data = {'label': [s['label'] for s in corpus['samples']]}
    lab = Datalab(data=data, label_name='label', verbosity=0)
    lab.find_issues(features=np.array(load(argv[1]), dtype=float), pred_probs=np.array(load(argv[2]), dtype=float),
                    issue_types={'label': {}, 'outlier': {}, 'near_duplicate': {}})
    issues = lab.get_issues()
    cols = [c for c in ('is_label_issue', 'label_score', 'is_outlier_issue', 'outlier_score', 'is_near_duplicate_issue',
                        'near_duplicate_score', 'near_duplicate_sets') if c in issues.columns]
    rows = json.loads(issues[cols].to_json(orient='records'))
    json.dump(rows, open(argv[3], 'w', encoding='utf-8'), indent=1)
    print(f"Datalab screened {len(rows)} samples of {corpus['id']}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
