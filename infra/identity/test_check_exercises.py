"""Prove check_exercises.py rejects a broken exercise register or procedures that disagree,
and exercise_followup.py makes each decision Section 4 of the training procedures sets.

Run from the repository root: python infra/identity/test_check_exercises.py
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from exercise_followup import decide  # noqa: E402

REG = os.path.join(HERE, 'training.yaml')
PROC = os.path.join(ROOT, 'tools', 'github', 'wiki', 'Security-Awareness-and-Training-Procedures.md')
read = lambda p: open(p, encoding='utf-8').read().replace('\r\n', '\n')
failed = []


def expect(name, ok):
    print(f"{'ok' if ok else 'FAILED'} {name}")
    if not ok:
        failed.append(name)


CASES = {
    'rounds once a year': ('reg', '  cadence: Periodic (Semi-Annual)\n  owner: Security Team (ISSM)', '  cadence: Periodic (Annual)\n  owner: Security Team (ISSM)'),
    'performer staff never phished': ('reg', '      statuses: [performer]\n', '      statuses: []\n'),
    'a status both phished and skipped': ('reg', "    - { status: vendor, reason:", "    - { status: government, reason: Tested twice,}\n    - { status: vendor, reason:"),
    'an inherited round with no delivery record': ('reg', 'delivery-performer-phishing.md', 'delivery-performer-results.md'),
    'no pretext test of the service desk': ('reg', '      bundles: [it-operations]\n', '      bundles: [platform-operator]\n'),
    'a failure no program records': ('reg', '  failures: [clicked, submitted, complied]', '  failures: [clicked, submitted, complied, ignored]'),
    'a refresher due in 60 days': ('reg', '      due_days: 14\n', '      due_days: 60\n'),
    'procedures with another threshold': ('proc', 'passes 10 percent', 'passes 20 percent'),
    'procedures that drop the refresher': ('proc', 'takes Recognizing and Reporting Social Engineering at KESTREL within', 'takes the refresher within'),
}
with tempfile.TemporaryDirectory() as tmp:
    reg, proc = os.path.join(tmp, 'training.yaml'), os.path.join(tmp, 'proc.md')
    for name, (which, old, new) in CASES.items():
        texts = {'reg': read(REG), 'proc': read(PROC)}
        assert texts[which].count(old) == 1, f'{name}: the case no longer matches'
        texts[which] = texts[which].replace(old, new)
        open(reg, 'w', encoding='utf-8').write(texts['reg'])
        open(proc, 'w', encoding='utf-8').write(texts['proc'])
        r = subprocess.run([sys.executable, os.path.join(HERE, 'check_exercises.py'), reg, proc], capture_output=True, text=True)
        expect(f'the check rejects {name}', r.returncode != 0)


def res(n, team='Mission Team 1', program='phishing-performer', result='no-action'):
    return {'dod_id': f'10000000{n:02d}', 'team': team, 'program': program, 'result': result}


ROUND = '2028-11-02'
d = decide({'round_date': ROUND, 'results': [res(1), res(2, result='reported')]})
expect('a clean round decides nothing', not any(d.values()))
d = decide({'round_date': ROUND, 'results': [res(1, result='clicked')]})
expect('a click assigns the refresher due in 14 days', d['refresher'] == [{'dod_id': '1000000001', 'course': 'social-engineering-refresher', 'due': '2028-11-16'}])
d = decide({'round_date': ROUND, 'results': [res(1, team='IT Operations', program='pretext-reset', result='complied')]})
expect('a pretext the service desk complied with assigns the refresher', len(d['refresher']) == 1)
d = decide({'round_date': ROUND, 'results': [res(1, result='submitted')], 'previous': [res(1, result='clicked')]})
expect('a second failure in a row goes to the team lead and the ISSM', [r['dod_id'] for r in d['repeat']] == ['1000000001'])
d = decide({'round_date': ROUND, 'results': [res(1, result='clicked')], 'previous': [res(1, result='reported')]})
expect('a failure after a report is not a repeat', d['repeat'] == [])
d = decide({'round_date': ROUND, 'results': [res(n, result='clicked' if n == 1 else 'no-action') for n in range(1, 11)]})
expect('a team at 10 percent gets no briefing', d['briefing'] == [])
d = decide({'round_date': ROUND, 'results': [res(n, result='clicked' if n < 3 else 'no-action') for n in range(1, 11)]})
expect('a team past 10 percent gets a briefing within 30 days', d['briefing'] == [{'team': 'Mission Team 1', 'tested': 10, 'failed': 2, 'due': '2028-12-02'}])
d = decide({'round_date': ROUND, 'results': [res(n, result='clicked') for n in range(1, 5)]})
expect('a team with fewer than five tested gets no briefing', d['briefing'] == [])
d = decide({'round_date': ROUND, 'results': [res(1, program='phishing-vendor'), res(2, program='pretext-reset', result='clicked')]})
expect('an unknown program or a result its kind cannot record is invalid', len(d['invalid']) == 2 and not d['refresher'])

if failed:
    sys.exit(f'{len(failed)} exercise cases failed')
print(f'{len(CASES)} broken copies rejected, and every follow-up decision matched the procedures')
