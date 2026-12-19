"""Prove hyperparameters.py captures what a run used, diffs it against the approved
baseline, alerts on an unaccounted change, and halts on one outside the bounds the
program permits, and that the entry point halts before the command runs. AI-4.18.1 and
AI-4.18.2.

Files go under temporary directories outside the repository, removed at the end.
Run from the repository root: python infra/pipeline/scripts/test_hyperparameters.py
"""
import json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hyperparameters as hp  # noqa: E402

failed = []


def expect(label, ok, detail=''):
    print(f"{'passed' if ok else 'FAILED'}: {label} {'' if ok else detail}")
    if not ok:
        failed.append(label)


BASE = {'pipeline': 'cloud-detection',
        'values': {'learning_rate': 0.001, 'epochs': 40, 'class_balance': 'inverse-frequency', 'augmentation_flip': 0.5},
        'bounds': {'learning_rate': {'min': 0.0001, 'max': 0.01}, 'epochs': {'min': 20, 'max': 80},
                   'class_balance': {'allowed': ['inverse-frequency']}, 'augmentation_flip': {'min': 0.4, 'max': 0.6}},
        'halt_on': ['class_balance', 'sample_weights*', 'augmentation_*'],
        'envelope': None}

used = hp.capture(['python', '-m', 'train', '--learning-rate', '0.001', '--epochs=40', '--class-balance', 'inverse-frequency'],
                  {'KESTREL_HP_AUGMENTATION_FLIP': '0.5', 'PATH': '/usr/bin'})
expect('captures arguments in both forms and the KESTREL_HP_ variables', used == BASE['values'], used)
d = hp.diff(BASE, used)
dec = hp.decide(BASE, d, {})
expect('an unchanged run neither alerts nor halts', not dec['alert'] and not dec['halt'] and not d['changed'])
expect('the diff names the baseline by digest', len(d['baseline_sha256']) == 64)

CASES = {
    'a learning rate changed through a submission override': ({'learning_rate': 0.005}, {}, True, False),
    'an epoch count outside its bounds, which is not a halt name': ({'epochs': 200}, {}, True, False),
    'class balancing switched off': ({'class_balance': 'none'}, {}, True, True),
    'flip augmentation moved past its bound': ({'augmentation_flip': 0.9}, {}, True, True),
    'flip augmentation moved within its bound': ({'augmentation_flip': 0.45}, {}, True, False),
    'a sampling weight added by a tuning sweep': ({'sample_weights_vessel': 3.0}, {}, True, True),
    'a change a change request accounts for': ({'learning_rate': 0.005}, {'kestrel.request': 'CHG-2099-0001'}, False, False),
    'a halt name out of bounds, which a request does not excuse': ({'class_balance': 'none'}, {'kestrel.request': 'CHG-2099-0001'}, False, True),
    'a request tag that is not a change record': ({'learning_rate': 0.005}, {'kestrel.request': 'see Slack'}, True, False),
}
for label, (change, tags, alert, halt) in CASES.items():
    dec = hp.decide(BASE, hp.diff(BASE, {**used, **change}), tags)
    expect(f'{label}: alert {alert}, halt {halt}', dec['alert'] == alert and dec['halt'] == halt, dec)
removed = {k: v for k, v in used.items() if k != 'class_balance'}
expect('removing a halt name halts', hp.decide(BASE, hp.diff(BASE, removed), {})['halt'])
env_base = dict(BASE, envelope={'bounds': {'learning_rate': {'min': 0.0005, 'max': 0.002}}})
expect('a certified envelope narrows the bounds', hp.outside('learning_rate', 0.003, {**BASE['bounds'], **env_base['envelope']['bounds']}))

tmp = tempfile.mkdtemp()
try:
    paths = {}
    for name, obj in (('base', BASE), ('used', {**used, 'learning_rate': 0.005}), ('tags', {}), ('ok', used)):
        paths[name] = os.path.join(tmp, name + '.json')
        json.dump(obj, open(paths[name], 'w', encoding='utf-8'))
    out = os.path.join(tmp, 'diff.json')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'hyperparameters.py'), 'diff', paths['base'], paths['used'], paths['tags'], out], capture_output=True, text=True)
    expect('the diff command exits 1 on an unaccounted change, which Splunk raises', r.returncode == 1 and json.load(open(out))['changed'])
    r = subprocess.run([sys.executable, os.path.join(HERE, 'hyperparameters.py'), 'diff', paths['base'], paths['ok'], paths['tags'], out], capture_output=True, text=True)
    expect('the diff command exits 0 on an unchanged run', r.returncode == 0)

    # The entry point halts before the command runs, and records the diff either way.
    import training_entrypoint as ep
    import training_env as te
    comp, _ = te.components('artifactory.kestrel.mil/ml/training-base@sha256:' + 'a' * 64, lambda c: '', [])
    envbase = os.path.join(tmp, 'environment-baseline.json')
    json.dump({'environment_sha256': te.env_hash(comp), 'components': comp}, open(envbase, 'w', encoding='utf-8'))
    q = lambda c: '0, 0\n' if 'memory.used' in ' '.join(c) else ''  # noqa: E731
    for label, arg, want in (('a sound run records its diff', '0.5', 0), ('a moved augmentation halts the run', '0.9', ep.HYPER_HALT)):
        root = tempfile.mkdtemp(dir=tmp)
        scratch, rec = os.path.join(root, 'scratch'), os.path.join(root, 'record')
        os.environ.update(KESTREL_RUN_RECORD_DIR=rec, KESTREL_HP_AUGMENTATION_FLIP=arg)
        cmd = [sys.executable, '-c', 'pass', '--learning-rate', '0.001', '--epochs', '40', '--class-balance', 'inverse-frequency']
        code = ep.run(['--baseline', envbase, '--hyperparameters', paths['base'], '--', *cmd], scratch, [], 1024, q, comp['image'], [])
        written = json.load(open(os.path.join(rec, 'environment.json'), encoding='utf-8'))
        expect(label, code == want and 'hyperparameter_diff' in written, (code, written.get('hyperparameter_diff')))

    # The hyperparameter-diff job decides again with the job's real tags.
    envrec = os.path.join(tmp, 'environment.json')
    d = hp.diff(BASE, {**used, 'learning_rate': 0.005})
    json.dump({'hyperparameter_diff': d}, open(envrec, 'w', encoding='utf-8'))
    cli = [sys.executable, os.path.join(HERE, 'hyperparameters.py'), 'redecide', paths['base'], envrec]
    for label, tags, want in (('redecide alerts on a change with no request', {}, 1),
                              ('redecide accepts a change a request accounts for', {'kestrel.request': 'CHG-2099-0002'}, 0)):
        json.dump(tags, open(paths['tags'], 'w', encoding='utf-8'))
        r = subprocess.run(cli + [paths['tags'], out], capture_output=True, text=True)
        expect(label, r.returncode == want, r.stderr)
    json.dump({}, open(envrec, 'w', encoding='utf-8'))
    r = subprocess.run(cli + [paths['tags'], out], capture_output=True, text=True)
    expect('redecide fails a run that recorded no diff', r.returncode == 1)
finally:
    for k in ('KESTREL_RUN_RECORD_DIR', 'KESTREL_HP_AUGMENTATION_FLIP'):
        os.environ.pop(k, None)
    shutil.rmtree(tmp, ignore_errors=True)

if failed:
    sys.exit(f'{len(failed)} hyperparameter cases failed')
print('every hyperparameter change was diffed, alerted, and halted as the baseline sets')
