"""Prove board_conditions.py holds the open board conditions list to its rules. GV-5.7.3.

Each case edits a copy of the register or of the decision log, runs the check on the
copies, and expects it to name the broken rule. Entries are matched by their key, which
survives the coordinator filling a placeholder. The committed list must pass.
Run from the repository root: python tools/authorization/test_board_conditions.py
"""
import json, os, re, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import board_conditions as B  # noqa: E402

REG = yaml.safe_load(open(B.REGISTER, encoding='utf-8'))
LOG = open(B.LOG, encoding='utf-8').read()
ROWS = B.open_conditions(LOG)
first = REG['conditions'][0]
confirm = next(e for e in REG['conditions'] if e['kind'] == 'confirm' and e.get('tier') == 'mission-data')
decide = next(e for e in REG['conditions'] if e['kind'] == 'decide')
row = next(r for r in ROWS if r['key'] == confirm['key'])


def entry(reg, k):
    return next(e for e in reg['conditions'] if e['key'] == k)


def reg_case(change):
    def apply(reg, log):
        change(reg)
        return reg, log
    return apply


def r3_case(change):
    """A case for rule (6), with the live confirmation date moved into the past so it applies on any clock."""
    def apply(reg, log):
        reg['live_confirmation']['due'] = '2000-01-01'
        change(reg)
        return reg, log
    return apply


CASES = {
    'an open condition with no entry': (reg_case(lambda r: r['conditions'].remove(entry(r, first['key']))), '(1)'),
    'an entry matching no open condition': (reg_case(lambda r: r['conditions'].append(dict(first, key='00000000'))), '(1)'),
    'an entry naming another deciding entry': (reg_case(lambda r: entry(r, first['key']).update({'from': 'CCB-2027-001'})), '(1)'),
    'a condition reworded in the log': (lambda r, l: (r, l.replace(row['condition'], row['condition'] + ', and more', 1)), '(1)'),
    'an entry with no component': (reg_case(lambda r: entry(r, confirm['key']).update(component=None)), '(2)'),
    'an unknown kind': (reg_case(lambda r: entry(r, confirm['key']).update(kind='maybe')), '(2)'),
    'an unknown standing': (reg_case(lambda r: entry(r, confirm['key']).update(test_traffic='probably not')), '(2)'),
    'a confirmation called no component': (reg_case(lambda r: entry(r, confirm['key']).update(test_traffic='no component')), '(2)'),
    'a decision given a traffic standing': (reg_case(lambda r: entry(r, decide['key']).update(test_traffic='not shown')), '(2)'),
    'a standing of none with no record': (reg_case(lambda r: entry(r, confirm['key']).pop('record')), '(3)'),
    'traffic on an open confirmation, not stopped': (
        reg_case(lambda r: entry(r, confirm['key']).update(test_traffic='carries', record='evidence/X/README.md', found='2099-01-02')), '(3)'),
    'traffic stopped a day after it was found': (
        reg_case(lambda r: entry(r, confirm['key']).update(test_traffic='carries', record='evidence/X/README.md', found='2030-01-02',
                                                            stopped='2030-01-03', reported='2030-01-03')), '(3)'),
    'a delivery after the clock': (reg_case(lambda r: r['delivered'].append({'date': '2099-01-31', 'record': 'x'})), '(4)'),
    'a production confirmation with no tier': (r3_case(lambda r: entry(r, confirm['key']).pop('tier')), '(6)'),
    'a production confirmation with no POA&M item': (r3_case(lambda r: entry(r, confirm['key']).update(poam=None)), '(6)'),
    'a confirmation on the other tier\'s item': (r3_case(lambda r: entry(r, confirm['key']).update(tier='flight-safety-and-keys')), '(6)'),
    'a confirmation on an item that does not exist': (r3_case(lambda r: entry(r, confirm['key']).update(poam='POAM-2099-001')), '(6)'),
    'no production traffic with no reason': (r3_case(lambda r: entry(r, confirm['key']).update(production=False)), '(6)'),
}

failed = []
with tempfile.TemporaryDirectory() as tmp:
    rp, lp = os.path.join(tmp, 'reg.yaml'), os.path.join(tmp, 'log.md')

    def run(reg, log):
        open(rp, 'w', encoding='utf-8').write(yaml.safe_dump(reg, sort_keys=False, allow_unicode=True))
        open(lp, 'w', encoding='utf-8').write(log)
        return subprocess.run([sys.executable, os.path.join(HERE, 'board_conditions.py'), '--check', rp, lp, '--no-page'],
                              capture_output=True, text=True)

    r = run(json.loads(json.dumps(REG, default=str)), LOG)
    early = json.loads(json.dumps(REG, default=str))
    early['live_confirmation']['due'] = '2000-01-01'
    if r.returncode or run(early, LOG).returncode:
        failed.append('the committed list')
        print(f'REJECTED: the committed list\n{r.stderr}')
    good = dict(json.loads(json.dumps(REG, default=str)))
    e = entry(good, confirm['key'])
    e.update(test_traffic='carries', record='evidence/X/README.md', found='2030-01-02', stopped='2030-01-02', reported='2030-01-02')
    if run(good, LOG).returncode:
        failed.append('traffic stopped and reported the day it was found')
    for name, (change, rule) in CASES.items():
        reg, log = change(json.loads(json.dumps(REG, default=str)), LOG)
        r = run(reg, log)
        ok = r.returncode != 0 and re.search(re.escape(rule), r.stderr) is not None
        if not ok:
            failed.append(name)
        print(f"{'rejected' if ok else 'NOT REJECTED AS EXPECTED'}: {name}")
# The page shows every open condition once.
page = B.page(REG, ROWS)
if sum(1 for line in page.splitlines() if re.match(r'\| \d+ \| CCB-', line)) != len(ROWS):
    failed.append('the page does not show every open condition once')
if failed:
    sys.exit(f'{len(failed)} cases failed: {failed}')
print(f'the committed list passes, traffic stopped the same day passes, and {len(CASES)} broken copies are rejected')
