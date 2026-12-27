"""Prove intake.py passes the committed deliveries register and rejects broken copies.

Each case copies the register and the records it reads, breaks one thing, and expects the
check to name the rule. The clock is set from the register's own latest date, never from
today, and every copy is written to a temporary folder outside the repository.
Run from the repository root: python tools/authorization/test_intake.py
"""
import copy, datetime as dt, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import intake as I  # noqa: E402

REG = yaml.safe_load(open(I.REGISTER, encoding='utf-8'))
dates = [I.day(r['sent']) for d in REG['deliveries'] for r in d.get('responses') or []]
dates += [I.day(d['recorded']) for d in REG['deliveries']] + [I.day(d['distributed']['date']) for d in REG['deliveries'] if d.get('distributed')]
CLOCK = max(dates)
tmp = tempfile.mkdtemp()
failed = []


def base():
    s = I.sources()
    s['clock'] = CLOCK
    return s


def files():
    """Copy every file the register names, so a case can edit one."""
    root = os.path.join(tmp, 'root')
    shutil.rmtree(root, ignore_errors=True)
    for d in REG['deliveries']:
        paths = list(d['files']) + [d.get('response_record')] + [p for r in d.get('responses') or [] for p in r.get('shown_by') or []]
        paths += [x['record'] for x in (d.get('draft_review'), d.get('distributed')) if x]
        for p in filter(None, paths):
            os.makedirs(os.path.dirname(os.path.join(root, p)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, p), os.path.join(root, p))
    return root


def run(name, change, rule, edit_files=None):
    reg, s = copy.deepcopy(REG), base()
    if edit_files:
        s['root'] = files()
        edit_files(s['root'])
    change(reg, s)
    errs = I.check(reg, s)
    ok = any(e.startswith(rule) for e in errs)
    print(f"{'rejected' if ok else 'NOT REJECTED AS EXPECTED'}: {name}")
    if not ok:
        failed.append(f'{name}: {errs}')


def d(reg, did):
    return next(x for x in reg['deliveries'] if x['id'] == did)


def edit_yaml(path, fn):
    def go(root):
        p = os.path.join(root, path)
        data = yaml.safe_load(open(p, encoding='utf-8'))
        fn(data)
        open(p, 'w', encoding='utf-8').write(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
    return go


def rehash(path):
    """After a delivery's data is edited in a case, record its new digest, so only the
    rule under test fails."""
    def go(reg, s):
        for x in reg['deliveries']:
            if path in x['files']:
                x['files'][path] = I.digest(path, s['root'])
    return go


errs = I.check(REG, base())
if errs:
    failed.append(f'the committed register: {errs}')

SAR_Y = 'evidence/RK/RK-1/RK-1.6/RK-1.6.1/delivery-sar.yaml'
RAR_Y = 'evidence/RK/RK-1/RK-1.7/RK-1.7.1/delivery-rar.yaml'
nothing = lambda reg, s: None  # noqa: E731

# (1)
run('a delivery edited after intake', nothing, '(1)',
    lambda root: open(os.path.join(root, 'evidence/RK/RK-1/RK-1.6/RK-1.6.1/delivery-sar.md'), 'a', encoding='utf-8').write('\nAn edit.\n'))
run('a delivery file missing', lambda reg, s: d(reg, 'SAR-2029-01')['files'].update({'evidence/RK/RK-1/RK-1.6/RK-1.6.1/delivery-sar-2.md': 'x'}), '(1)')
# (2)
run('a delivery date the delivery does not state', lambda reg, s: d(reg, 'RAR-2029-01').update(delivered=dt.date(2030, 3, 5), received=dt.date(2030, 3, 5)), '(2)')
run('a delivery recorded after the clock', lambda reg, s: d(reg, 'SAR-2029-01').update(recorded=CLOCK + dt.timedelta(days=1)), '(2)')
run('a delivery recorded before it was received', lambda reg, s: d(reg, 'CND-3-2030').update(recorded=dt.date(2030, 3, 26)), '(2)')
run('a draft review returned after the delivery', lambda reg, s: d(reg, 'SAR-2029-01')['draft_review'].update(returned=dt.date(2030, 2, 14)), '(2)')
run('a distribution before receipt', lambda reg, s: d(reg, 'RAR-2029-01')['distributed'].update(date=dt.date(2030, 3, 1)), '(2)')
# (3)
run('a cited path that does not exist, with no response', rehash(SAR_Y), '(3)',
    edit_yaml(SAR_Y, lambda y: y['findings'][0]['evidence'].append('tools/pentest/missing.yaml')))
# (4)
run('a response with no record that shows it', lambda reg, s: d(reg, 'SAR-2029-01')['responses'][0].update(shown_by=[]), '(4)')
run('a response dated before receipt', lambda reg, s: d(reg, 'SAR-2029-01')['responses'][0].update(sent=dt.date(2030, 2, 1)), '(4)')
run('a response its record does not carry', lambda reg, s: d(reg, 'RAR-2029-01')['responses'][0].update(id='RAR-R9'), '(4)')
run('a response record that does not exist', lambda reg, s: d(reg, 'CND-2-2030').update(response_record='evidence/RK/RK-1/RK-1.5/RK-1.5.3/missing.md'), '(4)')
# (5)
run('a recipient off the distribution list', lambda reg, s: reg['distribution'].remove('The government AO'), '(5)')
# (6)
run('a scoped control with no determination', lambda reg, s: s['scope']['implemented'].append('AC-99'), '(6)')
run('a determination outside the SCTM', lambda reg, s: s['sctm'].discard('AC-2'), '(6)')
run('a determination other than satisfied with nothing behind it', rehash(SAR_Y), '(6)',
    edit_yaml(SAR_Y, lambda y: next(x for x in y['determinations'] if x.get('finding')).update(finding='SAR-2030-099')))
# (7)
run('a stated risk with no source', rehash(RAR_Y), '(7)',
    edit_yaml(RAR_Y, lambda y: y['combined_risks'][0]['from'].append('SAR-2030-099')))
run('a SAR finding in no stated risk', rehash(RAR_Y), '(7)',
    edit_yaml(RAR_Y, lambda y: y.update(finding_risks=[r for r in y['finding_risks'] if r['id'] != 'SAR-2030-010'])))
run('a stated risk not entered', lambda reg, s: d(reg, 'RAR-2029-01')['entered'].pop('AGG-1'), '(7)')
run('a stated risk entered at another score', lambda reg, s: s['risks'][d(reg, 'RAR-2029-01')['entered']['AGG-2']].update(impact=1), '(7)')
run('a stated risk re-scored with no update stating the new score',
    lambda reg, s: s['risks'][d(reg, 'RAR-2029-01')['entered']['AGG-3']].update(updates=[]), '(7)')
run('a register entry the RAR reads at another score', rehash(RAR_Y), '(7)',
    edit_yaml(RAR_Y, lambda y: y['register_entries'][0].update(likelihood=5)))
# (8)
run('a RAR that names no reissue event', rehash(RAR_Y), '(8)', edit_yaml(RAR_Y, lambda y: y.update(reissue_on=[])))

shutil.rmtree(tmp, ignore_errors=True)
if failed:
    sys.exit(f'{len(failed)} expectations failed:\n  ' + '\n  '.join(failed))
print('the committed register passes and 22 broken copies are rejected')
