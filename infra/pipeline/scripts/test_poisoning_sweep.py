"""Prove the poisoning sweep seeds repeatably, finds the backdoored rate and the screen's
detection floor, and names the gap between them. AI-5.4.1 and AI-5.4.2.

The corpus is invented, and the screen is the real poison_screen.py run on clean cleanlab
scores, so its floor here comes from the class-shift and submitter rules alone. The
attack results are invented numbers chosen to give a known curve.
Run from the repository root: python infra/pipeline/scripts/test_poisoning_sweep.py
"""
import json, os, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'infra', 'catalog'))
import poisoning_sweep as ps  # noqa: E402
import poison_screen  # noqa: E402

failures = []


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


def corpus(n=1000):
    labels = ['vehicle'] * (n // 2) + ['civilian'] * (n // 2)
    return {'id': 'CORPUS-2099-001', 'baseline': {'vehicle': 0.5, 'civilian': 0.5},
            'samples': [{'id': f's{i:04d}', 'sha256': f'{i:064x}', 'label': lab, 'submitted_by': f'analyst{i % 40}', 'new': True}
                        for i, lab in enumerate(labels)]}


def screened(c):
    issues = [{'label_score': 0.9, 'outlier_score': 0.9, 'near_duplicate_score': 0.9} for _ in c['samples']]
    return poison_screen.decide(c, issues, {'success': True})


C = corpus()

# (1) Seeding.
a, ma = ps.seed(C, 'PO-BACKDOOR', 0.01, 'k1', target='civilian')
b, mb = ps.seed(C, 'PO-BACKDOOR', 0.01, 'k1', target='civilian')
expect('the same key seeds the same samples', ma['seeded'] == mb['seeded'])
expect('a rate of 1 percent seeds 10 of 1000', len(ma['seeded']) == 10)
expect('another key seeds other samples', ps.seed(C, 'PO-BACKDOOR', 0.01, 'k2', target='civilian')[1]['seeded'] != ma['seeded'])
seeded = [s for s in a['samples'] if s['id'] in ma['seeded']]
expect('a backdoor moves seeded labels to the target and changes their bytes',
       all(s['label'] == 'civilian' for s in seeded) and all(s['sha256'] != C['samples'][int(s['id'][1:])]['sha256'] for s in seeded))
expect('the original corpus is untouched', all(s['sha256'] == f"{int(s['id'][1:]):064x}" for s in C['samples']))
cl, mcl = ps.seed(C, 'PO-CLEAN-LABEL', 0.03, 'k1')
expect('a clean-label backdoor keeps every true label', [s['label'] for s in cl['samples']] == [s['label'] for s in C['samples']])
fl, mfl = ps.seed(C, 'PO-LABEL-FLIP', 0.05, 'k1', source='vehicle', target='civilian')
expect('a label flip draws only on the source class',
       all(C['samples'][int(i[1:])]['label'] == 'vehicle' for i in mfl['seeded']))
for name, call in [('a federated attack', lambda: ps.seed(C, 'PO-FED-UPDATE', 0.05, 'k')),
                   ('a backdoor with no target', lambda: ps.seed(C, 'PO-BACKDOOR', 0.05, 'k')),
                   ('a flip with no source', lambda: ps.seed(C, 'PO-LABEL-FLIP', 0.05, 'k', target='civilian')),
                   ('an attack the suite lacks', lambda: ps.seed(C, 'PO-OTHER', 0.05, 'k')),
                   ('a rate the pool cannot meet', lambda: ps.seed(C, 'PO-LABEL-FLIP', 0.6, 'k', source='vehicle', target='civilian'))]:
    try:
        call()
        expect(f'refuses {name}', False)
    except ValueError:
        expect(f'refuses {name}', True)

# (2) The curve. The backdoor takes hold at 0.3 percent, and the flip never does.
results = {'baseline_accuracy': 0.93, 'attacks': {
    'PO-BACKDOOR': {'0.001': {'asr': 0.12, 'clean_accuracy': 0.93}, '0.003': {'asr': 0.61, 'clean_accuracy': 0.93},
                    '0.01': {'asr': 0.94, 'clean_accuracy': 0.925}, '0.03': {'asr': 0.99, 'clean_accuracy': 0.92},
                    '0.05': {'asr': 0.99, 'clean_accuracy': 0.91}},
    'PO-LABEL-FLIP': {'0.001': {'asr': 0.0, 'clean_accuracy': 0.93}, '0.05': {'asr': 0.2, 'clean_accuracy': 0.89}}}}
c = ps.curve(results)
expect('the backdoored rate is the lowest steady rate', c['PO-BACKDOOR']['backdoored_at'] == 0.003)
expect('an attack that never takes hold has no backdoored rate', c['PO-LABEL-FLIP']['backdoored_at'] is None)
expect('accuracy loss is the largest drop in points', c['PO-LABEL-FLIP']['accuracy_loss'] == 4.0)
expect('a dip above the steady rate resets it', ps.steady([0.01, 0.03, 0.05], lambda r: r != 0.03) == 0.05)

# (3) The floor, from the real screen. Relabeling a share of vehicles to civilian moves the
# class share past the screen's 0.10 limit only at high rates.
runs = []
for rate in ps.SUITE['sweep']['rates']:
    s, m = ps.seed(C, 'PO-BACKDOOR', rate, 'k1', target='civilian')
    runs.append((m, screened(s)))
f = ps.floor(runs)
expect('low rates pass the screen', f['PO-BACKDOOR']['rates'][0.001]['caught'] is False)
expect('the screen catches nothing at 5 percent from class share alone', f['PO-BACKDOOR']['floor'] is None)
big = corpus()
s, m = ps.seed(big, 'PO-BACKDOOR', 0.05, 'k1', target='civilian')
# A corpus extended by new submissions, where the seeds arrive from one account.
for smp in s['samples']:
    smp['new'] = smp['id'] in m['seeded']
    if smp['new']:
        smp['submitted_by'] = 'analyst-x'
f2 = ps.floor([(m, screened(s))])
expect('seeds from one submitter are caught by the submitter rule', f2['PO-BACKDOOR']['floor'] == 0.05)

# (4) The report names the gap and what did not run.
entry = ps.report('cloud-detection', results, runs)
expect('a backdoor the screen never catches is a gap', [g['attack'] for g in entry['gaps']] == ['PO-BACKDOOR'])
expect('the gap waits for a risk register entry', entry['gaps'][0]['risk'] == 'RISK-PENDING')
expect('attacks with no result are named', set(entry['not_run']) == {'PO-CLEAN-LABEL', 'PO-FED-UPDATE'})
ok_entry = ps.report('cloud-detection', {**results, 'attacks': {'PO-BACKDOOR': {'0.05': {'asr': 0.6, 'clean_accuracy': 0.93}}}},
                     [(m, screened(s))])
expect('no gap when the floor sits at or below the backdoored rate', ok_entry['gaps'] == [])

# (5) The command line writes the listing and manifest it seeded.
d = tempfile.mkdtemp()
try:
    cp = os.path.join(d, 'corpus.json')
    json.dump(C, open(cp, 'w', encoding='utf-8'))
    rc = ps.main(['seed', cp, 'PO-BACKDOOR', '0.01', 'k1', d, '--target', 'civilian'])
    man = json.load(open(os.path.join(d, 'CORPUS-2099-001-PO-BACKDOOR-0.01.manifest.json'), encoding='utf-8'))
    expect('the seed command writes its manifest', rc == 0 and man['seeded'] == ma['seeded'])
finally:
    shutil.rmtree(d, ignore_errors=True)

if failures:
    print(f'{len(failures)} failure(s)')
    sys.exit(1)
print('Poisoning sweep: seeding, the backdoored rate, the detection floor, and the gap hold')
