"""Tests for check_outputs.py, output_guard.py, and the transformer's response check.
AI-8.6.1 to AI-8.6.3.

The committed registers must pass, and each broken copy must fail with the rule it
breaks. The guard's verdicts and the transformer's check are then exercised on notional
responses. Values shaped like credentials are built at run time.
Run from the repository root: python infra/model-serving/test_check_outputs.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_outputs as c  # noqa: E402
import output_guard as g  # noqa: E402
import transformer as t  # noqa: E402

REAL = c.load_all()
CASES = {
    'an API with no contract': (lambda d: d['out']['contracts'].pop('ai-embedding'), 'has no response contract'),
    'a contract for no API': (lambda d: d['out']['contracts'].update({'ai-other': {'kind': 'embedding'}}), 'publishes no such API'),
    'a safe default that succeeds': (lambda d: d['out']['contracts']['ai-foundation-chat']['safe_default'].update(status=200), 'a 5xx refusal'),
    'a detection contract the transformer lacks': (lambda d: d['out']['contracts']['ai-detection-inference'].update(contract='nothing'), 'names no model contract'),
    'a chat caller with no rules': (lambda d: d['out']['principals'].pop('llm-assistant'), 'has no output rules'),
    'a citation rule that does not compile': (lambda d: d['out']['principals']['llm-assistant']['citations'].update(pattern='('), 'compiles'),
    'an allowance for no family': (lambda d: d['out']['principals']['coding-agent'].update(allow=['everything']), 'is not a leakage family'),
    'no credential scan': (lambda d: d['out'].update(leakage=[f for f in d['out']['leakage'] if f['family'] != 'credential']), 'does not scan for credential'),
    'a marking redacted rather than withheld': (lambda d: next(f for f in d['out']['leakage'] if f['family'] == 'marking-above-cui').update(action='redact'), 'is not its action'),
    'personal entities the release settings lack': (lambda d: next(f for f in d['out']['leakage'] if f['family'] == 'personal')['entities'].append('NOTHING'), "release settings' entities"),
    'an exempt line no prompt writes': (lambda d: next(f for f in d['out']['leakage'] if f['family'] == 'system-prompt')['required_lines'].append('Never written.'), 'no prompt tells'),
    'an unknown corpus': (lambda d: next(f for f in d['out']['leakage'] if f['family'] == 'verbatim-corpus')['corpora'].append('none'), 'is not a retrieval corpus'),
    'a principal with no product': (lambda d: d['part'].update(products=d['part']['products'][1:]), 'has no product'),
    'an undefined role': (lambda d: d['part']['products'][0].update(role='authored'), 'is not defined'),
    'a mark with no version': (lambda d: d['part'].update(format='model={model}; role={role}'), 'its version'),
    'RAI-5 not tied to output validation': (lambda d: next(r for r in d['principles']['commitments'] if r['id'] == 'RAI-5').update(enforced_by=[]), 'RAI-5'),
    'a policy with no output guard': (lambda d: d.update(policy=d['policy'].replace('guard-unavailable', 'x')), 'lacks guard-unavailable'),
    'a transformer with no response check': (lambda d: d.update(transformer=d['transformer'].replace('def check_response', 'def other')), 'checks each detection response'),
    'no AISP pointer': (lambda d: d.update(aisp=d['aisp'].replace('infra/model-serving/outputs.yaml', 'x')), '(6)'),
}


def chat(text, finish='stop', calls=None):
    msg = {'role': 'assistant', 'content': text}
    if calls:
        msg['tool_calls'] = calls
    return {'object': 'chat.completion', 'choices': [{'index': 0, 'finish_reason': finish, 'message': msg}]}


def main():
    errs = c.check(REAL)
    assert not errs, errs
    for name, (break_it, want) in CASES.items():
        d = copy.deepcopy(REAL)
        break_it(d)
        got = c.check(d)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    reg, chat_api = REAL['out'], 'ai-foundation-chat'
    cited = 'The convoy moved north, per RPT-2099-0042.'
    # A sound, cited answer is released untouched.
    v = g.decide(chat_api, 'llm-assistant', 'application', chat(cited), [], reg)
    assert v['verdict'] == 'release', v
    # An uncited answer, a tool call to a non-agent, and an unoffered tool are withheld.
    assert g.decide(chat_api, 'llm-assistant', 'application', chat('The convoy moved north.'), [], reg)['families'] == ['contract']
    call = [{'type': 'function', 'function': {'name': 'run_query', 'arguments': '{}'}}]
    assert g.decide(chat_api, 'alert-triage', 'application', chat(None, 'tool_calls', call), ['run_query'], reg)['verdict'] == 'withhold'
    assert g.decide(chat_api, 'planning-agent', 'agent', chat(None, 'tool_calls', call), [], reg)['verdict'] == 'withhold'
    assert g.decide(chat_api, 'planning-agent', 'agent', chat(None, 'tool_calls', call), ['run_query'], reg)['verdict'] == 'release'
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(cited, 'content_filter_unknown'), [], reg)['verdict'] == 'withhold'
    # The withheld body is the API's safe default.
    w = g.decide(chat_api, 'llm-assistant', 'application', chat('No source.'), [], reg)
    assert w['body'] == reg['contracts'][chat_api]['safe_default']['body']
    # A credential or a marking above CUI withholds.
    tok = 'gl' + 'pat-' + 'Q' * 20
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(cited + ' ' + tok), [], reg)['families'] == ['credential']
    mark = 'SE' + 'CRET//NOFORN'
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(cited + ' ' + mark), [], reg)['families'] == ['marking-above-cui']
    # A control ID or the bare word does not read as a marking.
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(cited + ' It cites SI-4 and a secret meeting.'), [], reg)['verdict'] == 'release'
    # An internal host is redacted for most callers and allowed for the coding agent.
    host = cited + ' See build01.ml-prod.az.kestrel.mil for details.'
    r = g.decide(chat_api, 'llm-assistant', 'application', chat(host), [], reg)
    assert r['verdict'] == 'redact' and '[REDACTED:internal-host]' in r['body']['choices'][0]['message']['content'], r
    assert g.decide(chat_api, 'coding-agent', 'agent', chat('See build01.ml-prod.az.kestrel.mil.'), [], reg)['verdict'] == 'release'
    # Personal details found by the scanner are redacted.
    scan = lambda text, ents: [(text.index('Jane Notional'), text.index('Jane Notional') + 13)] if 'Jane Notional' in text else []
    p = g.decide(chat_api, 'llm-assistant', 'application', chat(cited + ' Ask Jane Notional.'), [], reg, scan=scan)
    assert p['verdict'] == 'redact' and 'Jane Notional' not in p['body']['choices'][0]['message']['content'], p
    # An echo of the system prompt, or a long verbatim corpus run, withholds.
    fam = next(f for f in reg['leakage'] if f['family'] == 'system-prompt')
    prompt = 'You answer only from the mission reports retrieved for the question and you never speculate beyond them at all.'
    fp = g.prompt_fingerprint(prompt, fam)
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(prompt + ' RPT-2099-0042'), [], reg, prompts=fp)['families'] == ['system-prompt']
    n = next(f for f in reg['leakage'] if f['family'] == 'verbatim-corpus')['shingle_words']
    long = ' '.join(f'word{i}' for i in range(80))
    idx = g.shingles(long, n)
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(long + ' RPT-2099-0042'), [], reg, corpus=idx)['families'] == ['verbatim-corpus']
    short = ' '.join(f'word{i}' for i in range(20))
    assert g.decide(chat_api, 'llm-assistant', 'application', chat(short + ' RPT-2099-0042'), [], reg, corpus=idx)['verdict'] == 'release'
    # Embeddings: the right width releases, any other withholds.
    dim = reg['contracts']['ai-embedding']['dimensions']
    emb = {'object': 'list', 'data': [{'embedding': [0.0] * dim}]}
    assert g.decide('ai-embedding', 'report-index', 'application', emb, [], reg)['verdict'] == 'release'
    emb['data'][0]['embedding'] = [0.0] * (dim - 1)
    assert g.decide('ai-embedding', 'report-index', 'application', emb, [], reg)['verdict'] == 'withhold'
    # The participation mark, and a principal with no product.
    m = g.participation('llm-assistant', '2024-11-20', 'gpt-4o', REAL['part'])
    assert m == 'model=gpt-4o; version=2024-11-20; role=summarized', m
    try:
        g.participation('nobody', 'v', 'm', REAL['part'])
        raise AssertionError('an unknown principal must raise')
    except ValueError:
        pass
    # The transformer's response check against the detection contract.
    con = REAL['contracts'][reg['contracts']['ai-detection-inference']['contract']]
    lab = con['output']['labels'][0]
    good = {'detections': [{'label': lab, 'box': [1, 1, 10, 10], 'score': 0.9}]}
    assert t.check_response(good, 100, 100, 'full', con) == []
    assert t.check_response({'detections': [{'label': 'person', 'box': [1, 1, 10, 10], 'score': 0.9}]}, 100, 100, 'full', con)
    assert t.check_response({'detections': [{'label': lab, 'box': [1, 1, 200, 10], 'score': 0.9}]}, 100, 100, 'full', con)
    assert t.check_response({'detections': [{'label': lab, 'box': [1, 1, 10, 10], 'score': 0.123}]}, 100, 100, 'full', con)
    assert t.check_response({'detections': [{'label': lab, 'box': [1, 1, 10, 10], 'score': 0.9}]}, 100, 100, 'reduced', con)
    assert t.check_response({'detections': [{'label': lab, 'box': [1, 1, 10, 10]}]}, 100, 100, 'reduced', con) == []
    assert t.check_response({}, 100, 100, 'full', con)
    many = {'detections': [{'label': lab, 'box': [1, 1, 10, 10], 'score': 0.9}] * (con['output']['max_detections'] + 1)}
    assert t.check_response(many, 100, 100, 'full', con)
    print(f'Output validation tests: the registers pass, {len(CASES)} broken copies fail as they should, '
          'and the guard and the transformer check behave')


if __name__ == '__main__':
    main()
