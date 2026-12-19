"""kestrel-train, the approved training image's entry point. AI-4.1.2, AI-4.13.2, and AI-3.2.1.

Every training job's command runs through it, and the job gate refuses one that does not:

  kestrel-train --baseline BASELINE --hyperparameters HP_BASELINE -- python -m package.train ...

It does four things, in order:
  (1) Refuses a node that is not fresh: the scratch directory still holds files, a
      device runs another process, or a device holds more memory than a fresh driver
      does. A crashed or preempted job skips its own wipe, so this check, not the job's
      code, decides whether the node is fit for the next job. Exit 70.
  (2) Hashes the assembled environment and compares it with the signed baseline, and
      halts on any difference rather than recording it and going on. Exit 71.
  (3) Runs the command, passing on SIGTERM and SIGINT so a cancelled job ends cleanly.
  (4) Wipes the scratch directory and every cache, whatever the command's result, and
      confirms each is empty. A failed wipe exits 72, so the node's next job refuses it.

A run that starts from a base model also has its mounted base files re-hashed against the
KESTREL_BASE_DIGESTS map its signed definition declares, before the command runs, and
exits 73 on any difference (AI-1.5.2 and AI-3.3.2). The submit job's base gate has already
matched that map to the model's signed evidence.

The hyperparameters the command will use are diffed against the pipeline's approved
baseline, named by --hyperparameters, and the difference goes into the environment
record for the run record (AI-4.18.1). A deviation that moves a name the baseline holds
outside its bounds exits 74 before the command runs, since only a merged baseline changes
those bounds (AI-4.18.2). The hyperparameter-diff job decides afterward whether a change
request accounts for the remaining deviations. A run with no baseline records none, so
its checkpoint cannot be promoted.

The node itself is deallocated when the cluster scales to zero after its last job
(TR-10), which is what clears the temporary disk and device memory for good.
"""
import datetime, json, os, shutil, signal, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import training_env  # noqa: E402
import model_provenance  # noqa: E402
import hyperparameters  # noqa: E402

NOT_FRESH, MISMATCH, WIPE_FAILED, BASE_CHANGED, HYPER_HALT = 70, 71, 72, 73, 74


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def settings():
    import yaml
    reg = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), 'training.yaml'), encoding='utf-8'))['environments']
    return reg['scratch'], reg['caches'], reg['device_memory_ceiling_mib']


def node_problems(scratch, ceiling, query=training_env.run_query):
    problems = []
    if os.path.isdir(scratch) and os.listdir(scratch):
        problems.append(f'{scratch} still holds {len(os.listdir(scratch))} entries from an earlier job')
    apps = [x for x in query(['nvidia-smi', '--query-compute-apps=pid', '--format=csv,noheader']).splitlines() if x.strip()]
    if apps:
        problems.append(f'{len(apps)} process(es) already run on the node\'s devices')
    for row in query(['nvidia-smi', '--query-gpu=index,memory.used', '--format=csv,noheader,nounits']).splitlines():
        if ',' not in row:
            continue
        index, used = (x.strip() for x in row.split(',', 1))
        if used.isdigit() and int(used) > ceiling:
            problems.append(f'device {index} holds {used} MiB, above the {ceiling} MiB a fresh driver holds')
    return problems


def wipe(paths):
    left = []
    for p in paths:
        if not os.path.isdir(p):
            continue
        for entry in os.listdir(p):
            full = os.path.join(p, entry)
            try:
                if os.path.isdir(full) and not os.path.islink(full):
                    shutil.rmtree(full)
                else:
                    os.remove(full)
            except OSError:
                pass
        if os.listdir(p):
            left.append(p)
    return left


def run(argv, scratch, caches, ceiling, query=training_env.run_query, image=None, dists=None):
    hp_path = None
    if len(argv) >= 4 and argv[2] == '--hyperparameters':
        hp_path, argv = argv[3], argv[:2] + argv[4:]
    if len(argv) < 4 or argv[0] != '--baseline' or argv[2] != '--':
        print(__doc__, file=sys.stderr)
        return 2
    baseline, command = argv[1], argv[3:]
    problems = node_problems(scratch, ceiling, query)
    if problems:
        print('This node is not fresh, so the job will not run on it:', *problems, sep='\n  ', file=sys.stderr)
        return NOT_FRESH
    comp, changed = training_env.components(image or os.environ.get('KESTREL_IMAGE_DIGEST', ''), query, dists)
    diffs = training_env.compare(json.load(open(baseline, encoding='utf-8')), comp, changed)
    if diffs:
        print('The environment differs from its baseline, so the run halts:', *diffs, sep='\n  ', file=sys.stderr)
        return MISMATCH
    # AI-1.5.2 and AI-3.3.2. Verify the base at load, not only at download, so a file
    # substituted after intake is caught where it would be used.
    if os.environ.get('KESTREL_BASE_DIGESTS'):
        changed_base = model_provenance.load_problems(os.environ.get('KESTREL_BASE_DIR', ''), json.loads(os.environ['KESTREL_BASE_DIGESTS']))
        if changed_base:
            print('The base model differs from its verified digests, so the run halts:', *changed_base, sep='\n  ', file=sys.stderr)
            return BASE_CHANGED
    # AI-3.2.1. The run record's environment half comes from the node itself, and the end
    # time is added once the command returns, whatever its result.
    record = os.environ.get('KESTREL_RUN_RECORD_DIR', os.path.join('outputs', 'kestrel'))
    os.makedirs(record, exist_ok=True)
    env_record = {'environment_sha256': training_env.env_hash(comp), 'verified': True,
                  'image': image or os.environ.get('KESTREL_IMAGE_DIGEST', ''), 'started': now()}
    # AI-4.18.1 and AI-4.18.2. Diff what the command will use, not what the file says.
    if hp_path:
        hp_base = json.load(open(hp_path, encoding='utf-8'))
        d = hyperparameters.diff(hp_base, hyperparameters.capture(command, os.environ))
        d['decision'] = hyperparameters.decide(hp_base, d, {})
        env_record['hyperparameter_diff'] = d
        if d['decision']['halt']:
            json.dump(env_record, open(os.path.join(record, 'environment.json'), 'w', encoding='utf-8'))
            print('The hyperparameters moved outside their bounds with no change request, so the run halts:',
                  *d['decision']['halt_reasons'], sep='\n  ', file=sys.stderr)
            return HYPER_HALT
    json.dump(env_record, open(os.path.join(record, 'environment.json'), 'w', encoding='utf-8'))
    os.makedirs(scratch, exist_ok=True)
    code = 1
    child = None
    try:
        child = subprocess.Popen(command)
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, lambda s, _f: child.send_signal(s))
        code = child.wait()
    finally:
        if child and child.poll() is None:
            child.kill()
        env_record.update(ended=now(), exit_code=code)
        json.dump(env_record, open(os.path.join(record, 'environment.json'), 'w', encoding='utf-8'))
        left = wipe([scratch, *caches])
        if left:
            print('These were not emptied, so the node is unfit for another job:', *left, sep='\n  ', file=sys.stderr)
            code = WIPE_FAILED
    return code


if __name__ == '__main__':
    s, c, m = settings()
    sys.exit(run(sys.argv[1:], s, c, m))
