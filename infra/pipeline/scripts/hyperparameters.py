"""Diff the hyperparameters a training run actually used against its pipeline's approved
baseline, record the difference, and decide whether it alerts or halts. AI-4.18.1 and
AI-4.18.2, under infra/pipeline/training.yaml.

The values come from what the run used, not from the definition file, since submission
overrides, environment variables, and tuning sweeps all bypass the file. The entry point
captures them from the training command's --name value arguments and from KESTREL_HP_
environment variables, before the command starts.

The baseline (definitions/hyperparameter-baseline.json, covered by the signed definition
manifest) holds the approved values, the bounds a value may move within, the names a run
may never change without review (halt_on), and, once a model is certified, the envelope
its certification approved. A deviation alerts unless the run's tags cite a change
request. A deviation on a halt_on name outside its bounds halts the run whatever its tags
say, since bounds change only through a merged and signed baseline.

  diff BASELINE USED TAGS OUT
      Write the difference record, which the run record carries. Exit 1 when a deviation
      is unaccounted for, which is the alert. Splunk raises the job's failure.
  redecide BASELINE ENVIRONMENT TAGS OUT
      Decide again on the difference the entry point recorded in the run's environment
      record, with the job's real tags, which the entry point cannot read. Exit 1 on the
      alert, as diff does.
"""
import fnmatch, hashlib, json, os, re, sys

REQUEST = re.compile(r'^CHG-\d{4}-\d{4}$')


def capture(command, environ):
    """The hyperparameters the run used, from its command line and KESTREL_HP_ variables."""
    used = {}
    args = list(command)
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith('--') and '=' in a:
            k, v = a[2:].split('=', 1)
            used[k.replace('-', '_')] = parse(v)
        elif a.startswith('--') and i + 1 < len(args) and not args[i + 1].startswith('--'):
            used[a[2:].replace('-', '_')] = parse(args[i + 1])
            i += 1
        i += 1
    for k, v in environ.items():
        if k.startswith('KESTREL_HP_'):
            used[k[len('KESTREL_HP_'):].lower()] = parse(v)
    return used


def parse(v):
    try:
        return json.loads(v)
    except (ValueError, TypeError):
        return v


def diff(baseline, used):
    """Every name whose value differs from the baseline, was added, or was removed."""
    want = baseline.get('values') or {}
    changed = {k: [want[k], used[k]] for k in sorted(set(want) & set(used)) if want[k] != used[k]}
    body = json.dumps(want, sort_keys=True).encode('utf-8')
    return {'baseline_sha256': hashlib.sha256(body).hexdigest(), 'pipeline': baseline.get('pipeline'),
            'changed': changed, 'added': {k: used[k] for k in sorted(set(used) - set(want))},
            'removed': sorted(set(want) - set(used))}


def outside(name, value, bounds):
    b = bounds.get(name)
    if b is None:
        return True
    if 'allowed' in b:
        return value not in b['allowed']
    return not isinstance(value, (int, float)) or not b.get('min', float('-inf')) <= value <= b.get('max', float('inf'))


def decide(baseline, d, tags):
    """Whether the deviation alerts and whether it halts, with the reasons."""
    request = str((tags or {}).get('kestrel.request', ''))
    accounted = bool(REQUEST.match(request))
    deviations = list(d['changed']) + list(d['added']) + d['removed']
    bounds = baseline.get('bounds') or {}
    # A certified model's envelope replaces the pipeline bounds where it sets a name.
    bounds = {**bounds, **((baseline.get('envelope') or {}).get('bounds') or {})}
    halts = []
    for k in deviations:
        if any(fnmatch.fnmatch(k, p) for p in baseline.get('halt_on') or []):
            value = d['changed'].get(k, [None, d['added'].get(k)])[1]
            if k in d['removed'] or outside(k, value, bounds):
                halts.append(f'{k} moved outside the bounds the program permits without review')
    return {'deviations': deviations, 'accounted_by': request if accounted else None,
            'alert': bool(deviations) and not accounted, 'halt': bool(halts), 'halt_reasons': halts}


def main(argv):
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    if argv[:1] in (['diff'], ['redecide']) and len(argv) == 5:
        baseline = load(argv[1])
        if argv[0] == 'diff':
            d = diff(baseline, load(argv[2]))
        else:
            d = load(argv[2]).get('hyperparameter_diff')
            if not d or d.get('baseline_sha256') != diff(baseline, {})['baseline_sha256']:
                print('The run recorded no hyperparameter diff against this baseline', file=sys.stderr)
                return 1
        d['decision'] = decide(baseline, d, load(argv[3]))
        json.dump(d, open(argv[4], 'w', encoding='utf-8'), indent=1)
        if d['decision']['alert']:
            print('Hyperparameters differ from the approved baseline with no change request:', *d['decision']['deviations'], sep='\n  ', file=sys.stderr)
            return 1
        print('Hyperparameters match the approved baseline, or the change request accounts for them')
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
