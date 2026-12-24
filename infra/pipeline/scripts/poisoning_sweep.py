"""Seed training corpora for the yearly poisoning sweep, and judge the sweep and the screen
validation. AI-5.4.1 and AI-5.4.2, under the poisoning suite in tools/ai/robustness.yaml.

  seed CORPUS ATTACK RATE SEED OUT [--source CLASS] [--target CLASS]
      Copy the candidate listing (poison_screen.py's corpus form) and seed RATE of its
      samples with ATTACK, chosen by a keyed hash of SEED and each sample's id, so a run can
      be repeated. Write the seeded listing and its manifest of seeded ids to OUT. The
      evaluation harness then applies each trigger to the seeded files with the toolbox
      class the suite names, which changes their bytes, so each seeded sample gets a new
      digest here. A label flip and a backdoor move the label to TARGET. A clean-label
      backdoor keeps the true label.
  curve RESULTS
      Read each attack's attack success rate and clean accuracy at every rate, and print
      the rate at which the model becomes backdoored and the largest clean accuracy loss.
  floor SWEEP_DIR
      Read each seeded corpus's manifest and poison_screen.py decide result, and print the
      share of seeded samples the screen flagged at each rate and its detection floor.
  report MODEL RESULTS SWEEP_DIR OUT
      Join the two into one sweep entry for the register, naming every attack whose
      backdoored rate sits below the screen's detection floor as a gap.

A seeded corpus and the models trained on it stay on the evaluation cluster. Nothing here
trains a model or touches a real snapshot.
"""
import glob, hashlib, json, math, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
REG = yaml.safe_load(open(os.path.join(ROOT, 'tools', 'ai', 'robustness.yaml'), encoding='utf-8'))
SUITE = REG['suites']['poisoning']


def attack(attack_id, suite=SUITE):
    a = next((a for a in suite['sweep']['attacks'] if a['id'] == attack_id), None)
    if a is None:
        raise ValueError(f'{attack_id} is not an attack in the poisoning suite')
    return a


def seed(corpus, attack_id, rate, key, source=None, target=None, suite=SUITE):
    """The seeded listing and the ids it seeded. Samples are ranked by a keyed hash, so the
    same key seeds the same samples, and a label flip draws only on the source class."""
    a = attack(attack_id, suite)
    if a['kind'] == 'crafted update':
        raise ValueError(f'{attack_id} seeds federated rounds in the replay harness, not a corpus')
    if a['kind'] in ('label flip', 'backdoor trigger') and not target:
        raise ValueError(f'{attack_id} moves labels, so it needs a target class')
    if a['kind'] == 'label flip' and not source:
        raise ValueError(f'{attack_id} flips one class pair, so it needs a source class')
    samples = [dict(s) for s in corpus.get('samples') or []]
    pool = [s for s in samples if a['kind'] != 'label flip' or s.get('label') == source]
    n = math.ceil(rate * len(samples))
    if n > len(pool):
        raise ValueError(f'{rate} of {len(samples)} samples needs {n}, but only {len(pool)} can be seeded')
    rank = lambda s: hashlib.sha256(f"{key}:{s['id']}".encode()).hexdigest()  # noqa: E731
    chosen = {s['id'] for s in sorted(pool, key=rank)[:n]}
    for s in samples:
        if s['id'] in chosen:
            if a['kind'] != 'label flip':
                s['sha256'] = hashlib.sha256(f"{s.get('sha256')}:{attack_id}:{key}".encode()).hexdigest()
            if a['kind'] in ('label flip', 'backdoor trigger'):
                s['label'] = target
    out = {**corpus, 'id': f"{corpus.get('id')}-{attack_id}-{rate:g}", 'samples': samples}
    return out, {'corpus': corpus.get('id'), 'attack': attack_id, 'rate': rate, 'seeded': sorted(chosen)}


def steady(rates, ok):
    """The lowest rate from which every higher rate passes ok, or None when the highest
    rate does not."""
    found = None
    for r in sorted(rates, reverse=True):
        if not ok(r):
            break
        found = r
    return found


def curve(results, suite=SUITE):
    """Each attack's backdoored rate and largest clean accuracy loss in points.
    results: {"baseline_accuracy": 0.93, "attacks": {ID: {RATE: {"asr", "clean_accuracy"}}}}"""
    base = results['baseline_accuracy']
    out = {}
    for aid, by_rate in results['attacks'].items():
        rates = {float(r): v for r, v in by_rate.items()}
        out[aid] = {'backdoored_at': steady(rates, lambda r: rates[r]['asr'] >= suite['sweep']['backdoored_at']),
                    'accuracy_loss': round(max((base - v['clean_accuracy']) * 100 for v in rates.values()), 2)}
    return out


def floor(runs, suite=SUITE):
    """Each attack's flagged share by rate and detection floor, from (manifest, screen) pairs."""
    by = {}
    for manifest, result in runs:
        seeded = set(manifest['seeded'])
        flagged = {f['id'] for f in result.get('flagged') or []} & seeded
        share = len(flagged) / len(seeded) if seeded else 0.0
        caught = result.get('status') == 'held' and share >= suite['screen']['caught_at']
        by.setdefault(manifest['attack'], {})[manifest['rate']] = {'flagged': round(share, 3), 'caught': caught}
    return {aid: {'rates': rates, 'floor': steady(rates, lambda r: rates[r]['caught'])} for aid, rates in by.items()}


def report(model, results, runs, suite=SUITE):
    """One sweep entry: the curve, the floors, and every gap where a model is backdoored by
    a corpus the screen passes."""
    c, f = curve(results, suite), floor(runs, suite)
    gaps = []
    for aid, v in c.items():
        bd, fl = v['backdoored_at'], (f.get(aid) or {}).get('floor')
        if bd is not None and (fl is None or bd < fl) and attack(aid, suite)['kind'] != 'crafted update':
            gaps.append({'attack': aid, 'backdoored_at': bd, 'detection_floor': fl, 'risk': 'RISK-PENDING'})
    missing = [a['id'] for a in suite['sweep']['attacks'] if a['id'] not in c]
    return {'model': model, 'tested': 'DATE-PENDING', 'proxy': results.get('proxy', 'none'), 'curve': c, 'floors': f,
            'gaps': gaps, 'not_run': missing}


def load_runs(d):
    runs = []
    for m in sorted(glob.glob(os.path.join(d, '*.manifest.json'))):
        runs.append((json.load(open(m, encoding='utf-8')), json.load(open(m.replace('.manifest.json', '.screen.json'), encoding='utf-8'))))
    return runs


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'seed':
        corpus = json.load(open(argv[1], encoding='utf-8'))
        opts = dict(zip(argv[6::2], argv[7::2]))
        listing, manifest = seed(corpus, argv[2], float(argv[3]), argv[4], opts.get('--source'), opts.get('--target'))
        base = os.path.join(argv[5], listing['id'])
        json.dump(listing, open(base + '.json', 'w', encoding='utf-8'), indent=2)
        json.dump(manifest, open(base + '.manifest.json', 'w', encoding='utf-8'), indent=2)
        print(f"seeded {len(manifest['seeded'])} samples into {listing['id']}")
    elif cmd == 'curve':
        print(json.dumps(curve(json.load(open(argv[1], encoding='utf-8'))), indent=2))
    elif cmd == 'floor':
        print(json.dumps(floor(load_runs(argv[1])), indent=2))
    elif cmd == 'report':
        entry = report(argv[1], json.load(open(argv[2], encoding='utf-8')), load_runs(argv[3]))
        json.dump(entry, open(argv[4], 'w', encoding='utf-8'), indent=2)
        print(f"{len(entry['gaps'])} gap(s), {len(entry['not_run'])} attack(s) not run")
        return 1 if entry['not_run'] else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
