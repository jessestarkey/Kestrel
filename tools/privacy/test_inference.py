"""Tests for inference.py. AI-8.8.1 and AI-8.8.2.

The committed register must pass, and each broken copy must fail with the rule it
breaks. The redact step is then exercised on notional chat and embedding requests.
Run from the repository root: python tools/privacy/test_inference.py
"""
import copy, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inference as inf  # noqa: E402

REG = yaml.safe_load(open(os.path.join(HERE, 'inference.yaml'), encoding='utf-8'))
D = inf.load_all()


def p(reg, name):
    return next(x for x in reg['principals'] if x['principal'] == name)


REG_CASES = {
    'an old baseline': (lambda r: r.update(baseline_version='0.9'), 'the approved baseline is'),
    'a principal left out': (lambda r: r['principals'].remove(p(r, 'coding-agent')), 'coding-agent'),
    'an unknown category': (lambda r: p(r, 'llm-assistant')['inputs'][0].update(category='prompts'), 'is not in the baseline'),
    'typed text with no technique': (lambda r: p(r, 'llm-assistant')['inputs'][0].update(applied_by='none', scan=[]), "category's technique"),
    'a requirement that does not exist': (lambda r: p(r, 'alert-triage')['inputs'][0].update(retained_under='PR-99'), 'is not a requirement'),
    'Presidio with nothing scanned': (lambda r: p(r, 'planning-agent')['inputs'][0].update(scan=[]), 'exactly when Presidio'),
    'an unscreened request sent on': (lambda r: r.update(unscreened='pass'), 'is refused'),
    'a residual with no request': (lambda r: r['residuals'][0].update(acceptance_request='none'), 'names no acceptance request'),
    'a log keeping prompts': (lambda r: r['logs'][0].update(content='prompts'), 'carries no prompt'),
    'a log element the PIA lacks': (lambda r: r['logs'][0].setdefault('elements', []).append('home address'), "telemetry collection does not name"),
    'a log with no need': (lambda r: r['logs'][0].pop('need'), 'states why'),
    'a DMP class that does not exist': (lambda r: r['logs'][0]['dmp'].update(what='Nothing'), 'which the DMP does not hold'),
}
DATA_CASES = {
    'Splunk keeping too little': (lambda d: d['platform']['retention'].update(searchable_days=90), "not the DMP's"),
    'a gateway logging bodies': (lambda d: d.update(gateway_tf=d['gateway_tf'].replace('body_bytes = 0', 'body_bytes = 8192', 1)), 'logs no request body'),
    'prompts allowed in logs': (lambda d: d['schema'].update(forbidden=['body']), 'forbids prompts'),
    'drift keeping raw inputs': (lambda d: d['drift']['reference'].update(retention='the raw inputs'), 'no raw inputs'),
    'feedback reading logs': (lambda d: d['feedback'].update(logging_pipelines='splunk'), 'reads no logs'),
    'a policy with no screening': (lambda d: d.update(policy=d['policy'].replace('pii-screen', 'x')), 'lacks pii-screen'),
}


def main():
    errs = inf.check(REG, D)
    assert not errs, errs
    for name, (break_it, want) in REG_CASES.items():
        r = copy.deepcopy(REG)
        break_it(r)
        got = inf.check(r, D)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    for name, (break_it, want) in DATA_CASES.items():
        d = copy.deepcopy(D)
        break_it(d)
        got = inf.check(REG, d)
        assert any(want in e for e in got), f'{name}: wanted "{want}", got {got}'
    mask = lambda s: s.replace('Jane Notional', '<PERSON>')
    body = {'messages': [{'role': 'system', 'content': 'Answer from Jane Notional reports.'},
                         {'role': 'user', 'content': 'What did Jane Notional report?'},
                         {'role': 'tool', 'content': 'Jane Notional wrote RPT-2099-0001.'}]}
    out, n = inf.redact('ai-foundation-chat', 'llm-assistant', body, REG, mask)
    assert n == 1 and out['messages'][1]['content'] == 'What did <PERSON> report?', out
    assert out['messages'][0]['content'] == body['messages'][0]['content'] and out['messages'][2]['content'] == body['messages'][2]['content']
    assert body['messages'][1]['content'] == 'What did Jane Notional report?', 'the input body must not change'
    # A principal that scans nothing passes untouched, and an unknown one raises.
    out, n = inf.redact('ai-foundation-chat', 'alert-triage', body, REG, mask)
    assert n == 0 and out == body
    try:
        inf.redact('ai-foundation-chat', 'nobody', body, REG, mask)
        raise AssertionError('an unknown principal must raise')
    except KeyError:
        pass
    # The embedding input, as a string and as a list.
    e = {'input': ['Ask Jane Notional', 'Nothing here']}
    r = copy.deepcopy(REG)
    p(r, 'report-index')['inputs'][0].update(scan=['user'], applied_by='presidio', category='training-text')
    out, n = inf.redact('ai-embedding', 'report-index', e, r, mask)
    assert n == 1 and out['input'] == ['Ask <PERSON>', 'Nothing here'], out
    out, n = inf.redact('ai-embedding', 'report-index', {'input': 'Ask Jane Notional'}, r, mask)
    assert n == 1 and out['input'] == 'Ask <PERSON>', out
    print(f'Inference privacy tests: the register passes, {len(REG_CASES) + len(DATA_CASES)} broken copies fail as they should, '
          'and redaction reaches only the scanned fields')


if __name__ == '__main__':
    main()
