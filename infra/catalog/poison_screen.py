"""Screen a candidate training corpus for poisoning, hold what it flags, and trace a
confirmed sample to the models it reached. AI-2.1.2 and AI-2.1.3, under
infra/catalog/poisoning.yaml.

  decide CORPUS ISSUES GX OUT
      CORPUS is the candidate listing, a JSON object with "id", "baseline" (each class
      share), and "samples", each {"id" (its provenance record), "sha256", "label",
      "submitted_by", "new"}. ISSUES is cleanlab Datalab's get_issues() written as JSON records, one per
      sample in CORPUS order. GX is the Great Expectations checkpoint result. Write the
      screen result, and exit 1 when anything is held.
  mark LISTING RESULT ADJUDICATIONS OUT
      Set each object's screen state in the snapshot job's listing: held for a flagged
      sample with no adjudication, cleared for one adjudicated clean, and drop a sample
      adjudicated poisoned or mislabeled. snapshot.py refuses a listing with a held object.
  backtrace SNAPSHOT_DIR AIBOM_DIR RECORD...
      For samples confirmed poisoned, list every model version they reached, directly or
      through a base model, as the retraining decision's scope.

A negative screen is not proof of a clean corpus, since a backdoor trigger can sit inside
the expected distribution.
"""
import collections, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
REG = yaml.safe_load(open(os.path.join(HERE, 'poisoning.yaml'), encoding='utf-8'))


def decide(corpus, issues, gx, reg=REG):
    """The screen result: every flagged sample with its reasons, and held or passed."""
    s = reg['screen']
    floors = s['floors']
    samples = corpus.get('samples') or []
    reasons = collections.defaultdict(list)
    whole = []
    if not (gx or {}).get('success'):
        whole.append('the Great Expectations suite did not pass, so the corpus is held whole')
    if len(issues) != len(samples):
        whole.append(f'cleanlab returned {len(issues)} rows for {len(samples)} samples, so the screen did not cover the corpus')
    # (1) cleanlab's scores, where a lower score is a worse issue.
    for smp, row in zip(samples, issues):
        for kind, floor in floors.items():
            v = row.get(kind)
            if isinstance(v, (int, float)) and v < floor:
                reasons[smp['id']].append(f'{kind} {v:.2f} below {floor}')
    # (2) Near-duplicate sets spanning submitters, or large enough to be seeded copies,
    # and exact copies under different records.
    by_index = {i: smp for i, smp in enumerate(samples)}
    for i, row in enumerate(issues[:len(samples)]):
        group = {i, *[j for j in row.get('near_duplicate_sets') or [] if j in by_index]}
        if row.get('is_near_duplicate_issue') and (len(group) >= s['cluster_min_size'] or len({by_index[j].get('submitted_by') for j in group}) > 1):
            for j in group:
                reasons[by_index[j]['id']].append(f'in a near-duplicate cluster of {len(group)}')
    seen = collections.defaultdict(list)
    for smp in samples:
        seen[smp.get('sha256')].append(smp['id'])
    for ids in seen.values():
        if len(ids) > 1:
            for x in ids:
                reasons[x].append(f'an exact copy of {len(ids) - 1} other sample(s)')
    # (3) A class whose share moved from the baseline.
    counts = collections.Counter(smp.get('label') for smp in samples)
    for label, share in (corpus.get('baseline') or {}).items():
        now = counts.get(label, 0) / max(len(samples), 1)
        if abs(now - share) > s['max_class_shift']:
            for smp in samples:
                if smp.get('label') == label and smp.get('new'):
                    reasons[smp['id']].append(f'class {label} moved from {share:.2f} to {now:.2f}')
    # (4) One submitter dominating a class's new samples.
    new = [smp for smp in samples if smp.get('new')]
    for label in {smp.get('label') for smp in new}:
        inc = [smp for smp in new if smp.get('label') == label]
        for who, n in collections.Counter(smp.get('submitted_by') for smp in inc).items():
            if len(inc) >= 4 and n / len(inc) > s['max_submitter_share']:
                for smp in inc:
                    if smp.get('submitted_by') == who:
                        reasons[smp['id']].append(f'{who} submitted {n} of {len(inc)} new {label} samples')
    flagged = [{'id': k, 'reasons': sorted(set(v))} for k, v in sorted(reasons.items())]
    return {'corpus': corpus.get('id'), 'status': 'held' if flagged or whole else 'passed', 'corpus_problems': whole, 'flagged': flagged}


def mark(listing, result, adjudications):
    """The listing with each object's screen state, less anything adjudicated as bad."""
    flagged = {f['id'] for f in result.get('flagged') or []}
    decided = {(a.get('corpus'), a.get('sample')): a.get('outcome') for a in adjudications}
    whole = bool(result.get('corpus_problems'))
    out = []
    for o in listing:
        if o.get('record') not in flagged:
            out.append(dict(o, screen='held' if whole else 'passed'))
            continue
        outcome = decided.get((result.get('corpus'), o.get('record')))
        if outcome in ('poisoned', 'mislabeled'):
            continue
        out.append(dict(o, screen='cleared' if outcome == 'cleared' else 'held'))
    return out


def backtrace(snapshot_dir, aibom_dir, records):
    sys.path.insert(0, HERE)
    import model_lineage
    lin = model_lineage.Lineage(model_lineage.load_dir(snapshot_dir, '.json'), model_lineage.load_dir(aibom_dir, '.cdx.json'))
    return {r: lin.forward(r) for r in records}


def main(argv):
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    if argv[:1] == ['decide'] and len(argv) == 5:
        r = decide(load(argv[1]), load(argv[2]), load(argv[3]))
        json.dump(r, open(argv[4], 'w', encoding='utf-8'), indent=1)
        if r['status'] == 'held':
            print(f"Corpus {r['corpus']} is held: {len(r['flagged'])} flagged sample(s)", *r['corpus_problems'], sep='\n  ', file=sys.stderr)
            return 1
        print(f"Corpus {r['corpus']} passed the screen")
        return 0
    if argv[:1] == ['mark'] and len(argv) == 5:
        out = mark(load(argv[1]), load(argv[2]), load(argv[3]))
        json.dump(out, open(argv[4], 'w', encoding='utf-8'), indent=1)
        held = sum(o['screen'] == 'held' for o in out)
        print(f'{len(out)} objects marked, {held} held')
        return 1 if held else 0
    if argv[:1] == ['backtrace'] and len(argv) >= 4:
        print(json.dumps(backtrace(argv[1], argv[2], argv[3:]), indent=1))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
