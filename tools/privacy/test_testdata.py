"""Prove testdata.py masks a set correctly and rejects broken registers. AP-3.1.1, AP-3.1.2.

Run from the repository root: python tools/privacy/test_testdata.py
"""
import copy, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import testdata

doc = testdata.load('tools', 'privacy', 'testdata.yaml')
live = testdata.load('tools', 'privacy', 'live-data.yaml')
clock = dt.date.fromisoformat(json.load(open(os.path.join(ROOT, 'tools', 'clock.json'), encoding='utf-8'))['as_of'])
failed = []


def ok(name, cond):
    print(f"{'ok' if cond else 'WRONG'}: {name}")
    if not cond:
        failed.append(name)


# Masking. The free-text step is stubbed, since Presidio is exercised by DA-1.7's tests.
KEY = b'notional-test-key'
recs = [{'track_id': 'T-1', 'mission_id': 'M-9', 'analyst_id': 'a.jones', 'detected_at': '2099-01-02T03:04:05', 'latitude': 34.12345,
         'longitude': -117.5, 'notes': 'Seen by a.jones', 'frame': {'review': 'blur'}, 'unlisted': 'secret'},
        {'track_id': 'T-1', 'mission_id': 'M-10', 'analyst_id': 'b.smith', 'detected_at': '2099-01-03T00:00:00', 'latitude': 34.2,
         'longitude': -117.4, 'notes': None, 'frame': None, 'unlisted': 'secret'}]
out = testdata.build('mt1-analyst-portal', recs, KEY, text_fn=lambda t: '<redacted>', seed=1, doc=doc)
ok('a repeated identifier keeps one token, so joins hold', out[0]['track_id'] == out[1]['track_id'] != 'T-1')
ok('a token does not contain the original', all('a.jones' not in json.dumps(o) for o in out))
ok('a different key gives different tokens', testdata.build('mt1-analyst-portal', recs, b'other', text_fn=str, seed=1, doc=doc)[0]['track_id'] != out[0]['track_id'])
ok('free text goes through the text step', out[0]['notes'] == '<redacted>' and out[1]['notes'] is None)
ok('generated times stay within the column', all(o['detected_at'][:10] in ('2099-01-02', '2099-01-03') for o in out))
ok('generated locations stay near the column', all(34.0 <= o['latitude'] <= 34.3 for o in out))
ok('a field the set does not classify never leaves the zone', all('unlisted' not in o for o in out))
try:
    testdata.build('mt1-analyst-portal', [dict(recs[0], frame={'review': 'none'})], KEY, text_fn=str, doc=doc)
    ok('a frame with no blur or crop record is refused', False)
except ValueError:
    ok('a frame with no blur or crop record is refused', True)

# Registers.
ok('the registers pass as they stand', testdata.check(doc, live, clock) == [])


def broken(name, edit, which='doc', when=clock):
    d, l = copy.deepcopy(doc), copy.deepcopy(live)
    edit(d if which == 'doc' else l)
    ok(f'rejected: {name}', testdata.check(d, l, when) != [])


broken('a dev/test spoke with no entry', lambda d: d['environments'].pop('plat-devtest'))
broken('live data with no approval', lambda d: d['environments']['mt1-devtest'].update(source='live'))
broken('a technique nobody approved', lambda d: d['field_classes']['time'].update(technique='shift'))
broken('a set built in the other team zone', lambda d: d['sets'][0].update(zone='kestrel-mt2-data-lake'))
broken('a set that reaches its spoke over another flow', lambda d: d['sets'][0].update(flow='F18'))
broken('a field with no class', lambda d: d['sets'][1]['fields'].update(callsign='callsign'))
broken('an approval relying on a control its spoke lacks', lambda l: l['decisions'][0]['relies_on'].append('the other team unreachable'), 'live')
broken('an approval with no disposal', lambda l: l['decisions'][0].pop('disposal'), 'live')
broken('an approval running past a year', lambda l: l['decisions'][0].update(decided=dt.date(2099, 1, 1), expires=dt.date(2100, 6, 1)), 'live')
broken('a decision with no deciders', lambda l: l['decisions'][0].update(deciders=[]), 'live')
broken('an approval expired without a verified disposal', lambda l: None, 'live', dt.date(2099, 1, 1))
refused = {'id': 'LDA-2099-002', 'request': 'Copy production reports to stage', 'decision': 'refused', 'deciders': ['Privacy officer'],
           'environment': 'mt1-devtest', 'rows': [3], 'decided': dt.date(2099, 1, 1)}
l2 = copy.deepcopy(live)
l2['decisions'].append(refused)
ok('a recorded refusal passes without approval fields', testdata.check(doc, l2, clock) == [])

if failed:
    sys.exit(f'{len(failed)} cases failed')
print('test data masking and the live data register behave as designed')
