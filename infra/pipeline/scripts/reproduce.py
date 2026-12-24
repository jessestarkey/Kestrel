"""Sample signed training runs, rebuild each from its run record alone, and compare the
reproduction with the original. AI-3.2.2, under AISP Section 6 and
infra/pipeline/reproduction.yaml.

  sample MONTH_KEY RECORD... [--bound RUN_ID...]
      Print the runs to reproduce: every promotion-bound run, and the share of the rest
      the register sets, drawn by a keyed hash of the month's key and each run's ID.
  plan RECORD OUT
      Write the Azure Machine Learning job the reproduction submits, built only from the
      fields the register lists. A record that cannot be rebuilt, such as one with no
      seed, is refused, and the refusal is itself a tracking record defect.
  compare ORIGINAL REPRODUCTION OUT
      Compare the reproduction's run record with the original's. Every input must match,
      and every metric must sit within its tolerance. Write the result, and exit 1 on a
      divergence, which opens a finding against the tracking record.
"""
import hashlib, hmac, json, os, sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_record  # noqa: E402

REG = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'reproduction.yaml'), encoding='utf-8'))
INPUTS = ['code_revision', 'definition_sha384', 'image', 'environment_sha256', 'dependency_lock_sha256', 'hyperparameters', 'base_model']


def drawn(key, run_id, rate):
    """Whether a run falls in the month's sample. The draw is uniform on [0, 1)."""
    h = hmac.new(key.encode(), run_id.encode(), hashlib.sha256).digest()
    return int.from_bytes(h[:8], 'big') / 2 ** 64 < rate


def sample(key, records, bound=(), reg=REG):
    rate = reg['sample']['other_signed_rate']
    return [r['run_id'] for r in records if r['run_id'] in bound or drawn(key, r['run_id'], rate)]


def defects(rec, reg=REG):
    """Why a record cannot be rebuilt from its own fields, as tracking record defects."""
    out = [f'the run record is incomplete: {p}' for p in run_record.check(rec)]
    if reg['seed_input'] not in (rec.get('hyperparameters') or {}):
        out.append(f"the hyperparameters carry no {reg['seed_input']}, so the run's randomness was not recorded")
    return out


def plan(rec, reg=REG):
    """The reproduction job, from the record alone."""
    bad = defects(rec, reg)
    if bad:
        raise ValueError('; '.join(bad))
    hp = rec['hyperparameters']
    inputs = {s['input']: {'type': 'uri_folder', 'mode': 'ro_mount', 'path': s['id'], 'kestrel_content_hash': s['content_hash']}
              for s in rec['snapshots']}
    env = {k: (str(hp[reg['seed_input']]) if str(v).startswith('from the seed') else v) for k, v in reg['environment'].items()}
    job = {'type': 'command', 'experiment_name': rec['experiment'] + reg['experiment_suffix'],
           'display_name': f"reproduce {rec['run_id']}", 'environment': rec['image'],
           'inputs': {**inputs, **hp}, 'environment_variables': env,
           'tags': {reg['tag']: rec['run_id'], 'kestrel.commit': rec['code_revision'],
                    'kestrel.definition_sha384': rec['definition_sha384'], 'kestrel.pipeline': rec['pipeline'],
                    'kestrel.approach': rec['approach'], 'kestrel.task': rec['task'],
                    'kestrel.expected_environment_sha256': rec['environment_sha256'],
                    'kestrel.expected_lock_sha256': rec['dependency_lock_sha256']}}
    if rec['base_model'].get('sha256'):
        job['tags']['kestrel.base_model'] = f"{rec['base_model']['registry_path']}@sha256:{rec['base_model']['sha256']}"
    return job


def compare(orig, repro, reg=REG):
    """The comparison and its findings. A finding is a divergence the tracking record must
    explain, never variance to accept."""
    findings = []
    for k in INPUTS:
        if orig.get(k) != repro.get(k):
            findings.append(f'{k} differs, so the reproduction did not run what the record says the original ran')
    snap = lambda r: sorted((s['input'], s['content_hash']) for s in r.get('snapshots') or [])  # noqa: E731
    if snap(orig) != snap(repro):
        findings.append('the snapshots differ by content hash')
    tol = reg['tolerance']
    metrics = {}
    for m, v in (orig.get('metrics') or {}).items():
        got = (repro.get('metrics') or {}).get(m)
        allowed = tol['metrics'].get(m, tol['default'])
        if got is None:
            findings.append(f'metric {m} was not logged by the reproduction')
            continue
        metrics[m] = {'original': v, 'reproduced': got, 'difference': round(abs(got - v), 6), 'tolerance': allowed}
        if abs(got - v) > allowed:
            findings.append(f'metric {m} moved {abs(got - v):.4f}, beyond its tolerance of {allowed}')
    same = orig['model']['sha256'] == repro['model']['sha256']
    return {'original': orig['run_id'], 'reproduction': repro['run_id'], 'outcome': 'diverged' if findings else 'reproduced',
            'metrics': metrics, 'weights_identical': same, 'findings': findings,
            'finding_to': reg['on_divergence']['finding_to'] if findings else None,
            'due_days': reg['on_divergence']['due_days'] if findings else None}


def main(argv):
    cmd = argv[0] if argv else ''
    load = lambda p: json.load(open(p, encoding='utf-8'))  # noqa: E731
    if cmd == 'sample' and len(argv) >= 3:
        recs, bound = argv[2:], []
        if '--bound' in recs:
            i = recs.index('--bound')
            recs, bound = recs[:i], recs[i + 1:]
        print('\n'.join(sample(argv[1], [load(p) for p in recs], set(bound))))
        return 0
    if cmd == 'plan' and len(argv) == 3:
        try:
            job = plan(load(argv[1]))
        except ValueError as e:
            print('The run cannot be rebuilt from its record, a tracking record defect:', e, file=sys.stderr)
            return 1
        json.dump(job, open(argv[2], 'w', encoding='utf-8'), indent=1)
        return 0
    if cmd == 'compare' and len(argv) == 4:
        r = compare(load(argv[1]), load(argv[2]))
        json.dump(r, open(argv[3], 'w', encoding='utf-8'), indent=1)
        print(f"{r['outcome']}: {len(r['findings'])} finding(s)")
        return 1 if r['findings'] else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
