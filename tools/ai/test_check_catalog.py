"""Prove check_catalog.py accepts the real catalog and rejects copies that break its rules.

Each case edits a copy of catalog.yaml or the AISP and expects the check to fail.
Run from the repository root: python tools/ai/test_check_catalog.py
"""
import copy, os, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CAT = yaml.safe_load(open(os.path.join(HERE, 'catalog.yaml'), encoding='utf-8'))
AISP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'AI-ML-Security-Plan.md'), encoding='utf-8').read()


def entry(c, eid):
    return next(e for e in c['entries'] if e['id'] == eid)


CASES = [
    ('reworded criteria', lambda c: c['categories']['dataset'].update(criteria='Provenance only'), None),
    ('an unknown category', lambda c: entry(c, 'pytorch').update(category='plugin'), None),
    ('an entry with no publisher', lambda c: entry(c, 'onnxruntime').pop('publisher'), None),
    ('a checkpoint with no ModelScan result', lambda c: entry(c, 'torchvision-detection-checkpoint')['evidence'].pop('ModelScan result'), None),
    ('a dataset with no label trust', lambda c: entry(c, 'kestrel-collection')['evidence'].pop('Label trust'), None),
    ('an entry the board never approved', lambda c: entry(c, 'safetensors').update(approved_by='AIRB-2028-099'), None),
    ('a suspension with no reason', lambda c: entry(c, 'onnxruntime').update(status='suspended'), None),
    ('a model relying on a suspended entry', lambda c: entry(c, 'torchvision').update(status='suspended', changed='2028-01-15', reason='A critical CVE'), None),
    ('a model relying on nothing', lambda c: [e['used_by'].remove('embedding') for e in c['entries'] if 'embedding' in e.get('used_by', [])], None),
    ('an entry used by an unknown model', lambda c: entry(c, 'pytorch')['used_by'].append('mystery-model'), None),
    ('a duplicated entry', lambda c: c['entries'].append(copy.deepcopy(entry(c, 'pytorch'))), None),
    ('the AISP drops the link', None, lambda a: a.replace('(AI-Component-Catalog)', '')),
]

failed = []
with tempfile.TemporaryDirectory() as tmp:
    cp, ap = os.path.join(tmp, 'catalog.yaml'), os.path.join(tmp, 'aisp.md')
    r = subprocess.run([sys.executable, os.path.join(HERE, 'check_catalog.py')], capture_output=True, text=True)
    if r.returncode:
        failed.append('the real catalog')
    print(f"{'passes' if not r.returncode else 'FAILS'}: the real catalog")
    for name, cedit, aedit in CASES:
        c = copy.deepcopy(CAT)
        if cedit:
            cedit(c)
        yaml.safe_dump(c, open(cp, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        open(ap, 'w', encoding='utf-8').write(aedit(AISP) if aedit else AISP)
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_catalog.py'), cp, ap], capture_output=True, text=True)
        # A broken copy also renders a different page, so only a rule other than (5) counts,
        # unless the case is about rule (5).
        hit = r.returncode and any(l.strip().startswith('(') and not l.strip().startswith('(5) the catalog page')
                                   for l in (r.stdout + r.stderr).splitlines())
        failed += [] if hit else [name]
        print(f"{'rejected' if hit else 'ACCEPTED'}: {name}")

if failed:
    sys.exit('Failed: ' + ', '.join(failed))
print(f'The real catalog passes, and {len(CASES)} broken copies are rejected')
