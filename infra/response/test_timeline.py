"""Prove timeline.py cites one preserved row per event, verifies each entry's time and
quote against that row, and holds the incident lead's decisions to the task. RS-2.2.4.

The cases build an export, answers, and a register under a temporary directory, dated from
the clock, so none depends on today's date or a placeholder.
Run from the repository root: python infra/response/test_timeline.py
"""
import datetime as dt, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as T  # noqa: E402

today = T.RA.clock()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


d = tempfile.mkdtemp()
try:
    csv_path = os.path.join(d, 'signins-INC-2099-0001.csv')
    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        f.write('utc,user,src_ip,result\n'
                '2099-01-14T03:12:44.120Z,notional.user,198.51.100.7,success\n'
                '2099-01-14T03:20:02.000Z,notional.user,198.51.100.7,failure\n')
    recs = T.rows([csv_path])
    expect('each preserved row is its own record', [r['id'] for r in recs] == ['signins-INC-2099-0001:1', 'signins-INC-2099-0001:2'])

    inc = {'key': 'INC-2099-0001', 'discovered': '2099-01-14T03:30:00Z', 'entities': ['notional.user']}
    body = T.request(inc, recs)[0]
    sent = body['messages'][1]['content']
    expect('the request names the task, marks the data untrusted, and uses the timeline prompt',
           sent.startswith('TASK: incident-timeline') and 'BEGIN UNTRUSTED RECORD DATA' in sent
           and body['messages'][0]['content'] == open(T.PROMPT_FILE, encoding='utf-8').read())

    answer = '\n'.join([
        '- 2099-01-14T03:20:02.000Z | A failed sign-in | [rec:signins-INC-2099-0001:2] "result: failure"',
        '- 2099-01-14T03:12:44.120Z | A sign-in from an outside address | [rec:signins-INC-2099-0001:1] "src_ip: 198.51.100.7"',
        '- 2099-01-14T04:00:00.000Z | A later sign-in | [rec:signins-INC-2099-0001:1] "result: success"',
        '- early that morning | A sign-in | [rec:signins-INC-2099-0001:1] "user: notional.user"',
        '- 2099-01-14T03:12:44.120Z | A sign-in | [rec:signins-INC-2099-0001:9] "user: notional.user"'])
    got = T.ordered(T.RA.verify(answer, recs, T.extra(recs)))
    by_claim = {p['claim']: p for p in got}
    expect('an entry whose time and quote are in its row is verified', by_claim['A failed sign-in']['verified']
           and by_claim['A sign-in from an outside address']['verified'])
    expect('an entry whose time its row does not record is a lead, not a finding', not by_claim['A later sign-in']['verified'])
    expect('an entry with no UTC time is unverified', not [p for p in got if p['subject'] == 'early that morning'][0]['verified'])
    expect('an entry citing a row the request did not carry is unverified',
           not [p for p in got if p['cites'][0]['record'].endswith(':9')][0]['verified'])
    expect('the draft is in time order', [p['subject'] for p in got if p['subject'][0].isdigit()] == sorted(p['subject'] for p in got if p['subject'][0].isdigit()))

    reg = os.path.join(d, 'timelines.yaml')

    def run(**over):
        item = {'id': 'TL-T-001', 'subject': '2099-01-14T03:20:02.000Z', 'claim': 'A failed sign-in', 'cites': by_claim['A failed sign-in']['cites'],
                'verified': True, 'disposition': 'accepted', 'decided_by': 'Notional incident lead', 'decided': today.isoformat(),
                'change': "Entered on INC-2099-0001's timeline"}
        r = {'date': (today - dt.timedelta(days=2)).isoformat(), 'task': T.TASK, 'incident': 'INC-2099-0001', 'prompt': T.PROMPT,
             'prompt_version': 1, 'model_version': '2024-11-20', 'items': [item]}
        for k, v in over.items():
            (item if k in item else r)[k] = v
        yaml.safe_dump({'runs': [r]}, open(reg, 'w', encoding='utf-8'), sort_keys=False)
        return T.check(reg)

    expect('a confirmed entry passes', run() == [])
    expect('an unverified entry confirmed onto the record is refused', any(e.startswith('(3)') for e in run(verified=False)))
    expect('an entry left pending past the window is refused', any(e.startswith('(4)') for e in run(disposition='pending', date=(today - dt.timedelta(days=30)).isoformat())))
    expect('a run naming no incident is refused', any(e.startswith('(6)') for e in run(incident='none')))
    expect('a run under another prompt is refused', any(e.startswith('(1)') or e.startswith('(6)') for e in run(prompt='PRM-007')))
finally:
    shutil.rmtree(d, ignore_errors=True)

expect('the committed record passes', T.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('timeline.py holds every case')
