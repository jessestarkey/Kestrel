"""Prove patterns.py reads only closed incidents and held exercises, needs two of them for
a pattern, and refuses an accepted pattern no improvement item records. RS-3.7.3.

The cases build records, answers, and registers under a temporary directory, dated from
the clock, so none depends on today's date or a placeholder.
Run from the repository root: python infra/response/test_patterns.py
"""
import datetime as dt, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import patterns as P  # noqa: E402

today = P.RA.clock()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


incidents = [{'key': 'INC-2099-0001', 'status': 'Closed', 'summary': 'A page reached no one because the route had no voice step'},
             {'key': 'INC-2099-0002', 'status': 'Open', 'summary': 'Still being handled'},
             {'key': 'INC-99-2', 'status': 'Closed', 'summary': 'A malformed key'}]
recs = P.records(incidents)
ids = {r['id'] for r in recs}
expect('a closed incident is read', 'incident/INC-2099-0001' in ids)
expect('an open incident or a malformed key is not read', 'incident/INC-2099-0002' not in ids and not any('INC-99-2' in i for i in ids))
ex = yaml.safe_load(open(os.path.join(HERE, 'exercises.yaml'), encoding='utf-8'))
pending = [c['id'] for c in ex['cycles'] + ex.get('functional_cycles', []) if c.get('held') in (None, 'DATE-PENDING')]
expect('an exercise not yet held is not read', not any(f'exercise/{p}' in ids for p in pending))
expect('every improvement item is read', all(f"improvement/{i['id']}" in ids for i in yaml.safe_load(open(P.IMPROVEMENTS, encoding='utf-8'))['items']))

answer = '\n'.join([
    '- Voice step missing | Pages without a voice step go unanswered | [rec:incident/INC-2099-0001] "the route had no voice step" | [rec:improvement/IMP-002] "had no voice step configured"',
    '- One exercise | Restore point unclear | [rec:improvement/IMP-001] "confirmed it by phone" | [rec:improvement/IMP-002] "did not fire"'])
got = P.RA.verify(answer, recs, P.extra(recs))
expect('a cause across an incident and an exercise is verified', got[0]['verified'])
expect('a cause resting on one exercise alone is unverified', not got[1]['verified'])

d = tempfile.mkdtemp()
try:
    imp, reg = os.path.join(d, 'improvements.yaml'), os.path.join(d, 'patterns.yaml')

    def run(recorded, disposition='accepted'):
        data = yaml.safe_load(open(P.IMPROVEMENTS, encoding='utf-8'))
        if recorded:
            data['items'][0]['pattern'] = 'PAT-T-001'
        yaml.safe_dump(data, open(imp, 'w', encoding='utf-8'), sort_keys=False, allow_unicode=True)
        item = {'id': 'PAT-T-001', 'subject': 'Voice step missing', 'claim': 'Pages without a voice step go unanswered',
                'cites': got[0]['cites'], 'verified': True, 'disposition': disposition, 'decided_by': 'Notional incident lead',
                'decided': today.isoformat()}
        item.update({'change': 'IMP-001 names this pattern'} if disposition == 'accepted' else {'reason': 'One cause, already tracked'})
        yaml.safe_dump({'runs': [{'date': (today - dt.timedelta(days=4)).isoformat(), 'task': P.TASK, 'prompt': 'PRM-007', 'prompt_version': 1,
                                  'model_version': '2024-11-20', 'items': [item]}]}, open(reg, 'w', encoding='utf-8'), sort_keys=False)
        return P.check(reg, imp)

    expect('an accepted pattern an item records passes', run(True) == [])
    expect('an accepted pattern no item records is refused', any(e.startswith('(3)') for e in run(False)))
    expect('an item naming a rejected pattern is refused', any(e.startswith('(6)') for e in run(True, 'rejected')))
finally:
    shutil.rmtree(d, ignore_errors=True)

expect('the committed record passes', P.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('patterns.py holds every case')
