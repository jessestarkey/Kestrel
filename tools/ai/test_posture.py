"""Prove the posture report draws each figure from its register, and moves when the register does.

The test loads the real sources, then changes one register at a time in a copy and checks
the matching row changes as the register says it should. The export is written to a
temporary file and must carry both tables.
Run from the repository root: python tools/ai/test_posture.py
"""
import copy, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import posture  # noqa: E402

BASE = posture.load()


def row(src, name):
    return next(r for r in posture.measures(src) if r.startswith(f'| {name} |')).split('|')[2].strip()


def changed(change):
    src = copy.deepcopy(BASE)
    change(src)
    return src


def retire(src):
    src['use_cases']['use_cases'][0]['status'] = 'retired'


def propose(src):
    u = copy.deepcopy(src['use_cases']['use_cases'][1])
    u.update(id='AIUC-099', status='proposed', tier='Low')
    src['use_cases']['use_cases'].append(u)


def close_one(src):
    d = next(d for d in src['board']['decisions'] if d.get('conditions'))
    d['conditions'][0]['closed'] = {'date': '2028-09-01', 'evidence': 'notional'}


def escalate(src):
    src['board']['escalations'] = [{'decision': 'AIRB-2027-007', 'date': '2028-09-02'}]


def close_findings(src):
    for f in src['vendor_risk']['findings']:
        f['state'] = 'closed'


def close_threat_models(src):
    for d in src['board']['decisions']:
        d['threat_model']['closed'] = '2028-08-05'


base_tiers = row(BASE, 'Use cases by tier')
base_cond = row(BASE, 'Board conditions')
total = sum(len(d.get('conditions') or []) for d in BASE['board']['decisions'])
CASES = [
    ('a retired use case leaves the tier count', changed(retire), 'Use cases by tier', lambda v: v != base_tiers),
    ('a proposed use case joins the backlog', changed(propose), 'Board decision backlog', lambda v: v.startswith('1 ')),
    ('a closed condition leaves the open count', changed(close_one), 'Board conditions', lambda v: v.startswith(f'{total - 1} open of {total}')),
    ('an escalation is counted', changed(escalate), 'Escalations to the steering committee', lambda v: v == '1'),
    ('closed threat model conditions are counted', changed(close_threat_models), 'Threat model conditions', lambda v: v.startswith('0 open')),
    ('the supplier tiers come from the vendor risk register', BASE, 'AI suppliers by tier',
     lambda v: v == ', '.join(f"{t} {sum(s['ai_tier'] == t for s in BASE['vendor_risk']['suppliers'])}" for t in posture.TIERS)),
    ('a closed supplier finding leaves the open count', changed(close_findings), 'Open AI supplier findings',
     lambda v: v == f"0 open of {len(BASE['vendor_risk']['findings'])}"),
    ('the regulatory gaps come from Section 5', BASE, 'Open regulatory gaps', lambda v: v.startswith('3,')),
]
failed = []
for label, src, name, ok_fn in CASES:
    v = row(src, name)
    ok = ok_fn(v)
    print(f"{'ok' if ok else 'WRONG'}: {label} ({v})")
    failed += [] if ok else [label]

models = posture.models(BASE)
for label, ok in (('every Assets model record is listed', all(f"| {m['name']} | " in '\n'.join(models) and f" | {m['assets']} |" in '\n'.join(models) for m in BASE['inventory']['models'].values())),
                  ('each vendor model lists the use cases on it', any('Foundation model deployment' in r and 'AIUC-005' in r for r in models)),
                  ('a retired use case leaves the vendor model row', not any('Foundation model deployment' in r and 'AIUC-004' in r for r in posture.models(changed(lambda s: s['use_cases']['use_cases'][3].update(status='retired'))))),
                  ('base tables unchanged by the cases', row(BASE, 'Board conditions') == base_cond)):
    print(f"{'ok' if ok else 'WRONG'}: {label}")
    failed += [] if ok else [label]

out = os.path.join(tempfile.mkdtemp(), 'export.md')
r = subprocess.run([sys.executable, os.path.join(HERE, 'posture.py'), '--export', out], capture_output=True, text=True)
text = open(out, encoding='utf-8').read() if r.returncode == 0 else ''
ok = '## Measures' in text and '## Model inventory' in text and '| Use cases by tier |' in text and 'as of 20' in text
print(f"{'ok' if ok else 'WRONG'}: the quarterly export carries both tables and its date")
failed += [] if ok else ['export']
os.remove(out) if os.path.exists(out) else None

if failed:
    sys.exit(f'{len(failed)} cases failed: ' + ', '.join(failed))
print(f'All {len(CASES) + 5} cases behaved as expected')
