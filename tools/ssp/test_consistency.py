"""Prove consistency.py meets every narrative sentence with every source inside the
gateway's limits, flags only from verified answers, and refuses an accepted flag whose
sentence still stands. GV-5.3.5.

The cases build answers, narratives, and review records under a temporary directory,
dated from the clock, so none depends on today's date or a placeholder.
Run from the repository root: python tools/ssp/test_consistency.py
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


sent = C.sentences('RK-1')
expect('the narrative splits into numbered sentences', len(sent) > 5 and sent[0][0] == 'S1')
reqs = C.plan(['RK-1'])
gw = C.RA.load('infra', 'network', 'ai-gateway.yaml')['apis']['ai-foundation-chat']['input']
expect('every request is one body that fits the gateway',
       all(len(r['body']) == 1 and sum(len(m['content']) for m in r['body'][0]['messages']) <= gw['max_prompt_chars'] for r in reqs))
expect('every request opens with a share of the narrative', all(r['records'][0]['id'].startswith('narrative/RK-1/') for r in reqs))
seen = {(r['records'][0]['id'], x['id']) for r in reqs for x in r['records'][1:]}
shares = {r['records'][0]['id'] for r in reqs}
srcs = {x['id'] for r in reqs for x in r['records'][1:]}
expect('every share of the narrative meets every source', len(seen) == len(shares) * len(srcs))
expect('the SADD intents and SIP selections are sources', any(s.startswith('intent/RK-1.') for s in srcs) and any(s.startswith('sip/RK-1.') for s in srcs))

narr = {'id': 'narrative/XX-1/0', 'text': 'Narrative sentences\nS1: The register holds every risk.\nS2: The check runs nightly.\nS3: Risks are scored monthly.'}
src = {'id': 'intent/XX-1.1', 'text': 'One register holds every risk. The check runs on every change.'}
answer = '\n'.join(['- S1 | supported | [rec:intent/XX-1.1] "One register holds every risk"',
                    '- S2 | contradicted: the check runs on every change | [rec:intent/XX-1.1] "The check runs on every change"',
                    '- S3 | supported | [rec:intent/XX-1.1] "scored monthly"',
                    '- S9 | supported | [rec:intent/XX-1.1] "One register holds every risk"'])
got = C.RA.verify(answer, [narr, src], C.extra([narr, src]))
expect('a supported sentence quoting its source is verified', got[0]['verified'])
expect('a contradiction quoting its source is verified', got[1]['verified'])
expect('a quote the source lacks is unverified', not got[2]['verified'])
expect('a sentence outside the request is unverified', not got[3]['verified'])

d = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(d, 'tools', 'ssp', 'narrative'))
    npath = os.path.join(d, 'tools', 'ssp', 'narrative', 'XX-1.md')
    open(npath, 'w', encoding='utf-8').write('The register holds every risk. The check runs nightly. Risks are scored monthly.\n')
    fl = C.flags('XX-1', got, root=d)
    claims = [f['claim'] for f in fl]
    expect('a sentence only an unverified answer supports is flagged', any(c.startswith('S3 ') for c in claims))
    expect('a verified contradiction is flagged', any(c.startswith('S2 contradicted') for c in claims))
    expect('a verified supported sentence is not flagged', not any(c.startswith('S1 ') for c in claims))
    path = os.path.join(d, 'consistency.yaml')

    def run(who='Marcus Oyelaran'):
        item = {'id': 'SSC-T-001', 'subject': 'tools/ssp/narrative/XX-1.md', 'claim': 'S2 is not supported by any source',
                'cites': [{'record': 'tools/ssp/narrative/XX-1.md', 'quote': 'The check runs nightly.'}], 'verified': True,
                'disposition': 'accepted', 'decided_by': who, 'decided': today.isoformat(), 'change': 'S2 now says the check runs on every change'}
        yaml.safe_dump({'runs': [{'date': (today - dt.timedelta(days=1)).isoformat(), 'task': C.TASK, 'prompt': 'PRM-007', 'prompt_version': 1,
                                  'model_version': '2024-11-20', 'items': [item]}]}, open(path, 'w', encoding='utf-8'), sort_keys=False)
        return C.check(path, root=d)

    expect('an accepted flag whose sentence still stands is refused', any('still carries' in e for e in run()))
    open(npath, 'w', encoding='utf-8').write('The register holds every risk. The check runs on every change. Risks are scored monthly.\n')
    expect('an accepted flag whose sentence was corrected passes', run() == [])
    expect('a decision by someone other than the ISSM or an ISSO is refused', any(e.startswith('(3)') for e in run('Dana Whitfield')))
finally:
    shutil.rmtree(d, ignore_errors=True)

expect('the committed record passes', C.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('consistency.py holds every case')
