"""Prove consistency.py reads each open POA&M item against its sources and refuses an item
changed on a flag no one accepted. RK-1.8.4.

The cases copy poam.yaml and write review records under a temporary directory, dated from
the clock, and match items by ID, so none depends on today's date or a placeholder.
Run from the repository root: python tools/poam/test_consistency.py
"""
import datetime as dt, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import consistency as C  # noqa: E402

today = C.RA.clock()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


items = yaml.safe_load(open(C.POAM, encoding='utf-8'))['items']
opened = [i['id'] for i in items if i['status'] != 'Completed']
done = [i['id'] for i in items if i['status'] == 'Completed']
recs = C.records()
expect('every open item is read as an open item', {r['id'][5:] for r in recs if r.get('open_item')} == set(opened))
expect('no record is sent twice', len({r['id'] for r in recs}) == len(recs))
expect('the last monthly review is read', any(r['id'].startswith('evidence/RK/RK-1/RK-1.8/RK-1.8.2/') for r in recs) or not opened)
test = C.extra(recs)
if opened:
    expect('a flag on an open item passes the task test', test({'subject': opened[0]}) is None)
expect('a flag on a completed item fails the task test', test({'subject': done[0]}) is not None)

d = tempfile.mkdtemp()
try:
    poam, reg = os.path.join(d, 'poam.yaml'), os.path.join(d, 'consistency.yaml')
    target = opened[0] if opened else done[0]
    run_day = (today - dt.timedelta(days=3)).isoformat()

    def write(corrected, disposition='accepted', **kw):
        data = yaml.safe_load(open(C.POAM, encoding='utf-8'))
        for it in data['items']:
            if it['id'] == target and corrected:
                it['corrections'] = [{'date': today.isoformat(), 'field': 'severity', 'from': 'Medium', 'to': 'High',
                                      'reason': 'The checklist rates the finding High', 'flag': 'PCR-T-001'}]
        yaml.safe_dump(data, open(poam, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        item = {'id': 'PCR-T-001', 'subject': target, 'claim': 'The severity disagrees with the checklist',
                'cites': [{'record': f'poam/{target}', 'quote': 'severity'}], 'verified': True, 'disposition': disposition,
                'decided_by': 'Marcus Oyelaran', 'decided': today.isoformat(), 'change': 'A correction citing this flag'}
        item.update(kw)
        if disposition == 'rejected':
            item.pop('change')
            item['reason'] = 'The checklist predates the fix'
        yaml.safe_dump({'runs': [{'date': run_day, 'task': C.TASK, 'prompt': 'PRM-007', 'prompt_version': 1,
                                  'model_version': '2024-11-20', 'items': [item]}]}, open(reg, 'w', encoding='utf-8'), sort_keys=False)
        return C.check(reg, poam)

    expect('an accepted flag carried into its item passes', write(True) == [])
    expect('an accepted flag the item does not cite is refused', any(e.startswith('(3)') for e in write(False)))
    expect('a correction citing a rejected flag is refused', any(e.startswith('(6)') for e in write(True, 'rejected')))
    expect('an accepted flag on an unknown item is refused', any('not a POA&M item' in e for e in write(True, subject='POAM-2099-999')))
finally:
    shutil.rmtree(d, ignore_errors=True)

expect('the committed record passes', C.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('consistency.py holds every case')
