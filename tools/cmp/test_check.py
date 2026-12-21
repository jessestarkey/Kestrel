"""Prove tools/cmp/check.py passes the CMP and its register and rejects each broken copy for its own reason.

Each case edits a copy of baselines.yaml or of the CMP page and runs the check on the pair.
Run from the repository root: python tools/cmp/test_check.py
"""
import os, re, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CHECK = os.path.join(HERE, 'check.py')
REG = open(os.path.join(HERE, 'baselines.yaml'), encoding='utf-8').read()
CMP = open(os.path.join(ROOT, 'tools', 'github', 'wiki', 'Configuration-Management-Plan.md'), encoding='utf-8').read()


def row(bid, **kw):
    def f(reg):
        next(b for b in reg['baselines'] if b['id'] == bid).update(kw)
    return f


def drop(*ids):
    def f(reg):
        reg['baselines'] = [b for b in reg['baselines'] if b['id'] not in ids]
    return f


def text(pattern, repl):
    def f(page):
        new, n = re.subn(pattern, repl, page, count=1, flags=re.M)
        assert n == 1, f'the case no longer matches the CMP: {pattern}'
        return new
    return f


# Each case: (edit to the register, edit to the page, text the failure must name).
CASES = {
    'a class with no baseline': (drop('runtime-baseline', 'container-hardening'), None, 'class releases: has no baseline'),
    'a baseline in no class': (row('segments', **{'class': 'paperwork'}), None, 'is not a configuration item class'),
    'a duplicate baseline': (row('segments', id='rule-base'), None, 'needs a unique ID'),
    'an owner that is not a team': (row('segments', owner='Tiger Team'), None, 'not a performer team'),
    'a CMP section that does not exist': (row('segments', cmp_section=99), None, 'Section 99 does not exist'),
    'a file that does not exist': (row('landing-zone', held_in=['infra/landing-zone-old']), None, 'does not exist'),
    'a check the workflow does not run': (row('segments', checked_by='python3 infra/network/check_nothing.py'), None, 'does not run in the Validate'),
    'a pending baseline with no phase': (row('fleet-firmware', status='pending', **{'from': 'Later'}), None, 'names the phase'),
    'a roles table missing a section author': (None, text(r'^\| Fleet Operations \| Writes', '| Fleet team | Writes'), 'does not name the Fleet Operations'),
    'a generated table edited by hand': (None, text(r'^\| Segment plan \|', '| Segment map |'), 'differs from baselines.yaml'),
    'an approval date that is not the version\'s': (None, text(r'^\*\*Approval Date:\*\* .*$', '**Approval Date:** 2026-01-01.'), 'approval date must be the date'),
    'an approval with no decision': (None, text(r'^\*\*Approved By:\*\* .*$', '**Approved By:** The Configuration Control Board, chaired by the chief engineer, in a meeting.'), 'and its decision'),
    'no modification rights': (None, text(r'^\*\*Modification Rights:\*\*', '**Edits:**'), 'must set Modification Rights'),
}


def run(tmp, reg_text, page_text):
    rp, pp = os.path.join(tmp, 'baselines.yaml'), os.path.join(tmp, 'cmp.md')
    open(rp, 'w', encoding='utf-8').write(reg_text)
    open(pp, 'w', encoding='utf-8').write(page_text)
    r = subprocess.run([sys.executable, CHECK, rp, pp], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


failed = []
with tempfile.TemporaryDirectory() as tmp:
    code, out = run(tmp, REG, CMP)
    if code != 0:
        failed.append('the CMP and its register: ' + out)
    for name, (reg_edit, page_edit, expect) in CASES.items():
        reg_text, page_text = REG, CMP
        if reg_edit:
            reg = yaml.safe_load(REG)
            reg_edit(reg)
            reg_text = yaml.safe_dump(reg, sort_keys=False, allow_unicode=True)
        if page_edit:
            page_text = page_edit(CMP)
        code, out = run(tmp, reg_text, page_text)
        if code == 0 or expect not in out:
            failed.append(f'{name}: expected a failure naming "{expect}", got: {out.strip()[:300]}')
        else:
            print(f'rejected: {name}')
if failed:
    sys.exit('\n'.join(failed))
print(f'The CMP and its register pass, and {len(CASES)} broken copies are rejected')
