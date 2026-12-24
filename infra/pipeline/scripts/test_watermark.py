"""Prove watermark.py derives repeatable per-recipient triggers, issues a release only on
shown durability, and attributes a recovered copy only beyond chance. AI-8.11.2.

The key, recipients, and match counts are invented.
Run from the repository root: python infra/pipeline/scripts/test_watermark.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import watermark as wm  # noqa: E402

failures = []
KEY = bytes(range(32))
CLASSES = ['vehicle', 'aircraft', 'vessel', 'radar', 'person', 'structure']
REG = copy.deepcopy(wm.REG)
REG['recipients'].append({'id': 'partner-x', 'what': 'Invented partner', 'approved_by': 'AIRB-2099-001'})


def expect(name, ok):
    print(f"{'ok' if ok else 'WRONG'}: {name}")
    if not ok:
        failures.append(name)


# (1) Triggers.
a = wm.triggers(KEY, 'onboard-detection', '2099.1', 'kestrel-fleet', CLASSES)
expect('a recipient gets the register count of triggers', len(a) == wm.REG['method']['triggers_per_recipient'])
expect('the same inputs give the same set', a == wm.triggers(KEY, 'onboard-detection', '2099.1', 'kestrel-fleet', CLASSES))
b = wm.triggers(KEY, 'onboard-detection', '2099.1', 'partner-x', CLASSES, REG)
expect('another recipient gets other seeds', not {t['seed'] for t in a} & {t['seed'] for t in b})
expect('another version gets other seeds', a[0]['seed'] != wm.triggers(KEY, 'onboard-detection', '2099.2', 'kestrel-fleet', CLASSES)[0]['seed'])
expect('another key gets other seeds', a[0]['seed'] != wm.triggers(b'other', 'onboard-detection', '2099.1', 'kestrel-fleet', CLASSES)[0]['seed'])
expect('targets spread across the classes', len({t['target'] for t in a}) == len(CLASSES))

# (2) Issue.
DUR = {d['id']: 0.9 for d in wm.REG['durability']}
e = wm.issue(KEY, 'onboard-detection', '2099.1', 'sha256:' + 'a' * 64, 'kestrel-fleet', DUR, 0.2)
expect('a release records its mark and waits for its date', len(e['mark']) == 16 and e['issued'] == 'DATE-PENDING')
for name, call in [('an unmarked model', lambda: wm.issue(KEY, 'cloud-detection', '1', 'sha256:' + 'a' * 64, 'kestrel-fleet', DUR, 0.2)),
                   ('an unapproved recipient', lambda: wm.issue(KEY, 'onboard-detection', '1', 'sha256:' + 'a' * 64, 'partner-y', DUR, 0.2)),
                   ('an artifact named by tag', lambda: wm.issue(KEY, 'onboard-detection', '1', 'latest', 'kestrel-fleet', DUR, 0.2)),
                   ('an untested quantization', lambda: wm.issue(KEY, 'onboard-detection', '1', 'sha256:' + 'a' * 64, 'kestrel-fleet',
                                                                  {k: v for k, v in DUR.items() if k != 'WM-QUANT'}, 0.2)),
                   ('a mark lost to fine-tuning', lambda: wm.issue(KEY, 'onboard-detection', '1', 'sha256:' + 'a' * 64, 'kestrel-fleet',
                                                                   {**DUR, 'WM-FINETUNE': 0.6}, 0.2)),
                   ('a mark that costs accuracy', lambda: wm.issue(KEY, 'onboard-detection', '1', 'sha256:' + 'a' * 64, 'kestrel-fleet', DUR, 1.5))]:
    try:
        call()
        expect(f'refuses {name}', False)
    except ValueError:
        expect(f'refuses {name}', True)

# (3) Attribution.
r = wm.attribute({'classes': 6, 'matches': {'kestrel-fleet': [92, 100], 'partner-x': [18, 100]}}, REG)
expect('a strong single match is attributed', r['outcome'] == 'attributed' and r['recipient'] == 'kestrel-fleet')
expect('the p-value is far below the limit', r['p_value'] < 1e-30)
r = wm.attribute({'classes': 6, 'matches': {'kestrel-fleet': [60, 100], 'partner-x': [17, 100]}}, REG)
expect('a weak match is inconclusive', r['outcome'] == 'inconclusive')
r = wm.attribute({'classes': 6, 'matches': {'kestrel-fleet': [90, 100], 'partner-x': [85, 100]}}, REG)
expect('two strong matches are inconclusive', r['outcome'] == 'inconclusive' and 'blend' in r['reason'])
r = wm.attribute({'classes': 2, 'matches': {'kestrel-fleet': [5, 6]}}, REG)
expect('too few triggers to beat chance is inconclusive', r['outcome'] == 'inconclusive' and 'chance' in r['reason'])
expect('the binomial tail is right on a known value', abs(wm.p_value(2, 2, 0.5) - 0.25) < 1e-12)
expect('no trigger set run is inconclusive', wm.attribute({'classes': 6, 'matches': {}})['outcome'] == 'inconclusive')

if failures:
    print(f'{len(failures)} failure(s)')
    sys.exit(1)
print('Watermarks: per-recipient triggers, release on shown durability, and attribution beyond chance hold')
