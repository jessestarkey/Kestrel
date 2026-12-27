"""Prove the compliance review assistant keeps every request inside the gateway's limits,
marks unsupported proposals unverified, and refuses a review record that lets a proposal
change a record without a person's decision. CO-1.3.5, RK-1.8.4, GV-2.1.6, GV-5.3.5, and
RS-3.7.3.

The cases build records, answers, and review records in memory or under a temporary
directory, dated from the clock, so none depends on today's date. The evidence-mapping
task stands in for every task in the record rules, since they share check_runs.
Run from the repository root: python tools/ai/test_review_assist.py
"""
import datetime as dt, json, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'evidence'))
import review_assist as RA  # noqa: E402
import mapping as M  # noqa: E402

today = RA.clock()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


# Requests fit the gateway: each message under 32,000 characters, each request under
# 64,000, the schema's closed fields only, and every record inside the untrusted markers.
gw = RA.load('infra', 'network', 'ai-gateway.yaml')['apis']['ai-foundation-chat']['input']
schema = json.load(open(os.path.join(ROOT, 'infra', 'landing-zone', 'ai-gateway', 'schemas', 'ai-foundation-chat.json'), encoding='utf-8'))
big = [{'id': f'r{i}', 'text': 'word ' * 3000} for i in range(12)] + [{'id': 'huge', 'text': 'x' * 90000}]
bodies = RA.request('evidence-mapping', big)
expect('every record is sent once', sum(b['messages'][1]['content'].count('RECORD rec:') for b in bodies) == len(big))
expect('every message fits the schema', all(len(m['content']) <= 32000 for b in bodies for m in b['messages']))
expect('every request fits the gateway', all(sum(len(m['content']) for m in b['messages']) <= gw['max_prompt_chars'] for b in bodies))
expect('the output ceiling fits', all(b['max_tokens'] <= gw['max_output_tokens'] for b in bodies))
expect('only fields the schema admits', all(set(b) <= set(schema['properties']) for b in bodies))
expect('records sit inside the untrusted markers', all('BEGIN UNTRUSTED RECORD DATA' in b['messages'][1]['content'] and
                                                      b['messages'][1]['content'].rstrip().endswith('END UNTRUSTED RECORD DATA') for b in bodies))

# verify(): a cited quote stands, and a missing record, a quote the record lacks, or no
# citation is unverified. The task's own test applies only after the citations hold.
recs = [{'id': 'evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md', 'candidates': ['AC-2'], 'text': 'Candidate controls: AC-2\nThe role disables dormant accounts after 35 days.'},
        {'id': 'completeness/cycle-1', 'gaps': ['AU-6'], 'text': 'Gap list for cycle-1: missing AU-6. Stale none.'}]
answer = '\n'.join([
    '- evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md | supports AC-2 | [rec:evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md] "disables dormant accounts after 35 days"',
    '- evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md | supports SC-7 | [rec:evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md] "disables dormant accounts"',
    '- evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md | supports AC-2 | [rec:evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md] "locks every account at once"',
    '- AU-6 | no current evidence | [rec:completeness/cycle-1] "missing AU-6"',
    '- AU-2 | no current evidence | [rec:completeness/cycle-1] "missing AU-6"',
    '- evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md | supports AC-2 | [rec:evidence/YY/YY-9/YY-9.9/YY-9.9.9/README.md] "disables dormant accounts"',
    '- evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md | supports AC-2 | no citation at all',
    'A line that is not a proposal'])
got = RA.verify(answer, recs, M.extra(recs))
expect('seven proposals parsed, prose ignored', len(got) == 7)
expect('a candidate control with its quote is verified', got[0]['verified'])
expect('a control the outcome does not claim is unverified', not got[1]['verified'] and 'does not claim' in got[1]['unverified_because'])
expect('a quote the record lacks is unverified', not got[2]['verified'])
expect('a gap on the report is verified', got[3]['verified'])
expect('a gap the report does not list is unverified', not got[4]['verified'])
expect('a record outside the request is unverified', not got[5]['verified'])
expect('a proposal with no citation is unverified', not got[6]['verified'])
expect('the empty answer yields nothing', RA.verify(RA.NOTHING, recs) == [])

# check_runs(): the record rules, on a copy of an evidence record and a temporary register.
issos = sorted(RA.holders('ISSO'))
d = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(d, 'evidence', 'XX', 'XX-1', 'XX-1.1', 'XX-1.1.1'))
    open(os.path.join(d, 'evidence', 'XX', 'XX-1', 'XX-1.1', 'XX-1.1.1', 'README.md'), 'w', encoding='utf-8').write('| Controls supported | AC-2 (partial) |\n')
    day = (today - dt.timedelta(days=5)).isoformat()

    def item(**kw):
        base = {'id': 'EVM-T-001', 'subject': 'evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md', 'claim': 'supports AC-2',
                'cites': [{'record': 'evidence/XX/XX-1/XX-1.1/XX-1.1.1/README.md', 'quote': 'disables dormant accounts'}], 'verified': True,
                'disposition': 'accepted', 'decided_by': issos[0], 'decided': today.isoformat(), 'change': 'The row lists AC-2'}
        base.update(kw)
        return {k: v for k, v in base.items() if v is not None}

    def run(items, date=day, **kw):
        r = {'date': date, 'task': 'evidence-mapping', 'prompt': 'PRM-007', 'prompt_version': 1, 'model_version': '2024-11-20', 'items': items}
        r.update(kw)
        path = os.path.join(d, 'mapping.yaml')
        yaml.safe_dump({'runs': [r]}, open(path, 'w', encoding='utf-8'), sort_keys=False)
        return M.check(path, root=d)

    rule = lambda errs, n: any(e.startswith(f'({n})') for e in errs)
    expect('an accepted, verified, applied proposal passes', run([item()]) == [])
    expect('a rejected proposal with a reason passes', run([item(disposition='rejected', change=None, reason='The record shows only the plan')]) == [])
    expect('a recent pending proposal passes', run([item(disposition='pending', decided_by=None, decided=None, change=None)]) == [])
    expect('an unverified proposal accepted is refused', rule(run([item(verified=False)]), 3))
    expect('a decision by someone who is not an ISSO is refused', rule(run([item(decided_by='Dana Whitfield')]), 3))
    expect('an accepted proposal with no change is refused', rule(run([item(change=None)]), 3))
    expect('a rejection with no reason is refused', rule(run([item(disposition='rejected', change=None)]), 3))
    expect('an accepted control missing from its record is refused', rule(run([item(claim='supports AU-6')]), 3))
    expect('a decision before the run is refused', rule(run([item(decided=(today - dt.timedelta(days=9)).isoformat())]), 3))
    expect('a proposal pending past its window is refused',
           rule(run([item(disposition='pending', decided_by=None, decided=None, change=None)], date=(today - dt.timedelta(days=45)).isoformat()), 4))
    expect('a proposal with no citation is refused', rule(run([item(cites=[])]), 2))
    expect('an unknown disposition is refused', rule(run([item(disposition='noted')]), 3))
    expect('a prompt version the inventory lacks is refused', rule(run([item()], prompt_version=9), 1))
    expect('a run for another task is refused', rule(run([item()], task='policy-gap'), 1))
    expect('a run dated after the clock is refused', rule(run([item()], date=(today + dt.timedelta(days=3)).isoformat()), 1))
    expect('two proposals with one ID are refused', rule(run([item(), item()]), 2))
finally:
    shutil.rmtree(d, ignore_errors=True)

# (5) Once the assistant is in use, a periodic task needs a run in every full period.
reg = RA.load('tools', 'ai', 'use-cases.yaml')
uc = RA.scope(reg)
uc['assistant']['in_use'] = dt.date(today.year - 1, 1, 1)
d = tempfile.mkdtemp()
try:
    path = os.path.join(d, 'runs.yaml')
    yaml.safe_dump({'runs': []}, open(path, 'w', encoding='utf-8'))
    errs = RA.check_runs(path, 'poam-consistency', reg=reg)
    expect('a monthly task in use with no runs misses its periods', any(e.startswith('(5)') for e in errs))
    months = RA.periods('Periodic (Monthly)', uc['assistant']['in_use'], today)
    yaml.safe_dump({'runs': [{'date': f'{m}-15', 'task': 'poam-consistency', 'prompt': 'PRM-007', 'prompt_version': 1,
                              'model_version': '2024-11-20', 'items': []} for m in months]}, open(path, 'w', encoding='utf-8'))
    expect('a monthly task with a run each month passes', RA.check_runs(path, 'poam-consistency', reg=reg) == [])
    yaml.safe_dump({'runs': []}, open(path, 'w', encoding='utf-8'))
    expect('an event-driven task in use needs no periodic run', RA.check_runs(path, 'ssp-consistency', reg=reg) == [])
finally:
    shutil.rmtree(d, ignore_errors=True)

# The committed register passes.
expect('the committed evidence mapping record passes', M.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('review_assist.py and mapping.py hold every case')
