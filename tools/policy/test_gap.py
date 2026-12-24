"""Prove gap.py sends each document with the controls it carries out, derives its flags
only from verified answers, and refuses an accepted flag that names no page. GV-2.1.6.

The cases build answers and review records in memory or under a temporary directory,
dated from the clock, so none depends on today's date or a placeholder.
Run from the repository root: python tools/policy/test_gap.py
"""
import datetime as dt, json, os, shutil, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gap as G  # noqa: E402

today = G.RA.clock()
failed = []


def expect(name, ok):
    print(f"{'held' if ok else 'WRONG'}: {name}")
    if not ok:
        failed.append(name)


fw = G.framework()
policy = dict(G.parts_for('policy', fw))
text = json.load(open(G.STATEMENTS, encoding='utf-8'))['controls']
shaped = [f for f in fw['statements'] if any(p['part'] == 'a.1.(a)' for p in text.get(f'{f}-1', []))]
expect('the policy carries the policy half of every family first control that has one',
       shaped and all(f'{f}-1 a.1.(a)' in policy for f in shaped) and not any(k.endswith(' b.') for k in policy))
amp = dict(G.parts_for('amp', fw))
expect('the AMP carries the AC and IA controls in the SCTM', 'AC-2 a.' in amp and any(k.startswith('IA-') for k in amp))
expect('the AMP carries no family it does not hold', not any(k.startswith('CM-') for k in amp))
secs = G.sections('Account-Management-Plan')
expect('the document control, approval, and review sections are left out', not any('Document Control' in s['text'][:40] for s in secs))
expect('every section fits beside a group of parts', all(len(s['text']) <= G.SECTION_CHARS for s in secs))
reqs = G.plan(['amp'])
gw = G.RA.load('infra', 'network', 'ai-gateway.yaml')['apis']['ai-foundation-chat']['input']
expect('every AMP request fits the gateway', all(sum(len(m['content']) for m in r['body']['messages']) <= gw['max_prompt_chars'] for r in reqs))
expect('every AMP request pairs one section with one group of parts', all([x['id'].split('/')[0] for x in r['records']] == ['controls', r['records'][1]['id'].split('/')[0]] for r in reqs))

group = {'id': 'controls/amp/0', 'text': 'Control parts\nAC-2 a.: Define and document the types of accounts allowed\nAC-2 b.: Assign account managers;'}
section = {'id': 'Account-Management-Plan#1.0', 'text': 'Every account type is listed in Section 1, and IT Operations manages each account.'}
answer = '\n'.join(['- AC-2 a. | addressed | [rec:Account-Management-Plan#1.0] "Every account type is listed in Section 1"',
                    '- AC-2 b. | addressed | [rec:Account-Management-Plan#1.0] "the ISSM assigns managers"',
                    '- AC-9 a. | addressed | [rec:Account-Management-Plan#1.0] "Every account type is listed"',
                    '- AC-2 a. | not addressed | [rec:Account-Management-Plan#1.0] "Every account type is listed"'])
got = G.RA.verify(answer, [group, section], G.extra([group, section]))
expect('an addressed part quoted from the section is verified', got[0]['verified'])
expect('a quote the section lacks is unverified', not got[1]['verified'])
expect('a part outside the request is unverified', not got[2]['verified'])
expect('a claim other than addressed is unverified', not got[3]['verified'])
flags = G.gaps('amp', got, fw)
subjects = {f['subject'] for f in flags}
expect('a verified addressed part raises no flag', 'AC-2 a.' not in subjects)
expect('a part addressed only by an unverified answer is flagged', 'AC-2 b.' in subjects)
expect('every flag quotes the control text', all(f['cites'][0]['quote'] == amp[f['subject']] for f in flags))

d = tempfile.mkdtemp()
try:
    path = os.path.join(d, 'gap.yaml')

    def run(change):
        item = {'id': 'PGA-T-001', 'subject': 'AC-2 b.', 'claim': 'not addressed', 'cites': [{'record': 'controls/amp', 'quote': amp['AC-2 b.']}],
                'verified': True, 'disposition': 'accepted', 'decided_by': 'Notional document owner', 'decided': today.isoformat(), 'change': change}
        yaml.safe_dump({'runs': [{'date': (today - dt.timedelta(days=2)).isoformat(), 'task': G.TASK, 'prompt': 'PRM-005', 'prompt_version': 1,
                                  'model_version': '2024-11-20', 'items': [item]}]}, open(path, 'w', encoding='utf-8'), sort_keys=False)
        return G.check(path)

    expect('an accepted flag naming its page passes', run('Account-Management-Plan Section 1 now names the account manager') == [])
    expect('an accepted flag naming no page is refused', any(e.startswith('(3)') for e in run('Fixed')))
    stmts = json.load(open(G.STATEMENTS, encoding='utf-8'))
    stmts['controls'].pop('AC-2')
    alt = os.path.join(d, 'statements.json')
    json.dump(stmts, open(alt, 'w', encoding='utf-8'))
    real, G.STATEMENTS = G.STATEMENTS, alt
    try:
        expect('an SCTM control with no statement text is refused', any(e.startswith('(6) AC-2:') for e in G.check(G.REGISTER)))
    finally:
        G.STATEMENTS = real
finally:
    shutil.rmtree(d, ignore_errors=True)

expect('the committed record passes', G.check() == [])
if failed:
    sys.exit(f'{len(failed)} case(s) wrong: ' + '; '.join(failed))
print('gap.py holds every case')
