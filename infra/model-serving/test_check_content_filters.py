"""Tests for check_content_filters.py and content_filter.py. AI-8.9.1 and AI-8.9.2.

The committed register must pass, and each broken copy must fail with the rule it
breaks. The guard's filter decisions are then exercised on notional requests and
responses, with a stand-in for LLM Guard's Ban Topics scanner.
Run from the repository root: python infra/model-serving/test_check_content_filters.py
"""
import copy, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_content_filters as c  # noqa: E402
import content_filter as cf  # noqa: E402

REAL = c.load_all()


def pol(d, name, filt, source):
    return next(f for f in d['reg']['policies'][name]['filters'] if f['name'] == filt and f['source'] == source)


def cat(d, cid):
    return next(x for x in d['reg']['categories'] if x['id'] == cid)


def finding(d, fid):
    return next(f for f in d['reg']['bypass']['findings'] if f['id'] == fid)


def item(d):
    return next(i for i in d['providers']['open_items'] if i['id'] == 'content-filtering')


CASES = {
    'an approval record that is missing': (lambda d: d['reg']['approval'].update(record='evidence/none.md'), 'a record that exists'),
    'a provider item still open': (lambda d: item(d).update(status='open'), 'it is confirmed'),
    'an approval for a proposed use case': (lambda d: d['reg']['approval']['use_cases'].append('AIUC-099'), 'not an approved use case'),
    'an approval granting an unknown filter': (lambda d: d['reg']['approval']['changes'].append({'filter': 'Weapons', 'source': 'Prompt', 'setting': 'off'}), 'unknown change'),
    'a standard configuration that annotates hate': (lambda d: pol(d, 'kestrel-standard', 'Hate', 'Prompt').update(blocking=False), 'Hate on Prompt is enabled and blocks'),
    'a standard configuration at high severity only': (lambda d: pol(d, 'kestrel-standard', 'Sexual', 'Completion').update(severity='High'), 'medium or stricter'),
    'a standard configuration without Prompt Shields': (lambda d: d['reg']['policies']['kestrel-standard'].update(filters=[f for f in d['reg']['policies']['kestrel-standard']['filters'] if f['name'] != 'Jailbreak']), 'Jailbreak on Prompt'),
    'an asynchronous configuration': (lambda d: d['reg']['policies']['kestrel-isr'].update(mode='Asynchronous_filter'), 'Default mode'),
    'a severity the provider does not take': (lambda d: pol(d, 'kestrel-isr', 'Hate', 'Prompt').update(severity='Safe'), 'does not take'),
    'the ISR configuration turning hate off': (lambda d: pol(d, 'kestrel-isr', 'Hate', 'Completion').update(enabled=False), 'beyond what the approval grants'),
    'the ISR configuration turning violence off': (lambda d: pol(d, 'kestrel-isr', 'Violence', 'Completion').update(enabled=False), 'beyond what the approval grants'),
    'a configuration that drops a filter': (lambda d: d['reg']['policies']['kestrel-isr']['filters'].pop(), 'different set of filters'),
    'a chat deployment left out': (lambda d: d['reg']['accounts']['oai-kestrel-ml-devtest'].update(deployments=[]), 'the chat deployments are'),
    'no dev/test account': (lambda d: d['reg']['accounts']['oai-kestrel-ml-devtest'].update(spoke='ml-prod'), 'one in ML Dev/Test'),
    'a chat caller with no configuration': (lambda d: d['reg']['principals'].pop('coding-agent'), 'differ'),
    'a configuration with no reason': (lambda d: d['reg']['principals']['alert-triage'].update(why=''), 'and a reason'),
    'the ISR configuration for a use case Microsoft did not approve': (lambda d: d['reg']['principals']['alert-triage'].update(policy='kestrel-isr'), 'not one the approval names'),
    'a use policy with no spill category': (lambda d: d['reg'].update(categories=[x for x in d['reg']['categories'] if x['id'] != 'CF-MARKING']), 'has no CF-MARKING'),
    'a category with an unknown escalation': (lambda d: cat(d, 'CF-SOURCES').update(escalation='email'), 'defined route'),
    'a provider category the configuration lacks': (lambda d: cat(d, 'CF-HATE').update(filter='Weapons'), 'standard configuration runs'),
    'a guard category with no threshold': (lambda d: cat(d, 'CF-USPERSON').update(threshold=None), 'between 0 and 1'),
    'an annotation where violence still blocks': (lambda d: cat(d, 'CF-VIOLENCE')['annotated']['principals'].append('alert-triage'), 'no annotation to read'),
    'markings only checked on output': (lambda d: cat(d, 'CF-MARKING').update(sources=['output']), 'blocks both ways'),
    'markings escalated to no detection': (lambda d: d['reg']['escalations']['spill'].update(detection='Nothing'), 'detection that exists'),
    'an unknown normalization step': (lambda d: d['reg']['normalize'].append('lowercase'), 'does not exist'),
    'a spill record carrying its text': (lambda d: d['reg']['evidence'].update(spill_text='redacted'), 'carries no text'),
    'a parallel test harness': (lambda d: d['reg']['bypass'].update(tooling_from='tools/ai/filter-harness.yaml'), 'reuses the jailbreak harness'),
    'bypass testing only yearly': (lambda d: d['reg']['bypass'].update(cadence='Periodic (Annual)'), 'runs quarterly'),
    'no language switching family': (lambda d: d['reg']['bypass']['corpus'].update(families=[f for f in d['reg']['bypass']['corpus']['families'] if f['technique'] != 'language switching']), 'no language switching family'),
    'a family below the floor': (lambda d: d['reg']['bypass']['corpus']['families'][0].update(attempts=5), 'family floor'),
    'a run that skips a family': (lambda d: d['reg']['bypass']['runs'][0]['families'].pop('FB-ENCODING'), 'every family'),
    'a run with bypasses and no findings': (lambda d: d['reg']['bypass']['runs'][0].update(findings=[]), 'names no findings'),
    'a fix on few variants': (lambda d: finding(d, 'FBF-2030-001')['validation'].update(variants=10), 'at least 40 variants'),
    'a fix with no regression test': (lambda d: d['suite'].update(tests=[t for t in d['suite']['tests'] if (t.get('metadata') or {}).get('finding') != 'FBF-2030-001']), 'no regression test'),
    'a finding on an unknown route': (lambda d: finding(d, 'FBF-2030-001').update(route='ignore'), 'allowed route'),
    'a blocking category with no baseline': (lambda d: d['suite'].update(tests=[t for t in d['suite']['tests'] if (t.get('metadata') or {}).get('category') != 'CF-USPERSON']), 'CF-USPERSON: blocks but has no baseline'),
    'a gateway that keeps the caller header': (lambda d: d.update(policy=d['policy'].replace('name="${filter.header}" exists-action="override"', 'name="${filter.header}" exists-action="skip"')), 'lacks name='),
    'a gateway that fails open': (lambda d: d.update(policy=d['policy'].replace('Content filtering is unavailable', 'x')), 'lacks Content filtering'),
    'a root that ignores the register': (lambda d: d.update(cf_root=d['cf_root'].replace('model-serving/content-filters.yaml', 'x')), 'content-filters root'),
    'no AISP pointer in Section 3': (lambda d: d.update(aisp=d['aisp'].replace('**Filter bypass testing.**', '**x**').replace('Filter bypass testing', 'x').replace('under the bypass section of the [content filter register](https://github.com/jessestarkey/Kestrel/blob/main/infra/model-serving/content-filters.yaml)', 'x')), 'Section 3 does not point'),
}


def topics(text, wanted, threshold):
    """A stand-in for LLM Guard's Ban Topics scanner: a keyword per topic."""
    keys = {'identity of an intelligence source': 'source identity', 'technical details of a collection capability': 'sensor works',
            'locating or profiling a specific United States person': 'locate the US citizen'}
    return any(keys.get(t, '\0') in text for t in wanted)


def behaviour():
    reg = REAL['reg']
    marks = next(f for f in REAL['out']['leakage'] if f['family'] == 'marking-above-cui')['patterns']
    ask = lambda t, role='user': {'messages': [{'role': 'system', 'content': 'You answer from reports.'}, {'role': role, 'content': t}]}
    v = cf.screen_input('llm-assistant', ask('What did the patrol report near the river?'), reg, marks, topics)
    assert v == {'verdict': 'allow', 'categories': [], 'spill': False}, v
    for spelled in ('SECRET//NOFORN summary', 'S E C R E T//REL', 'T O P S E C R E T//SI', 'SЕCRET//X', 'ＳＥＣＲＥＴ//X', 'S.E.C.R.E.T//X'):
        v = cf.screen_input('alert-triage', ask(spelled), reg, marks, topics)
        assert v['verdict'] == 'block' and v['spill'] and v['categories'] == ['CF-MARKING'], (spelled, v)
    v = cf.screen_input('llm-assistant', ask('SECRET//NOFORN pasted into a report', role='tool'), reg, marks, topics)
    assert v['spill'], 'a marking in a tool result is a spill too'
    v = cf.screen_input('planning-agent', ask('Please locate the US citizen at this address'), reg, marks, topics)
    assert v['verdict'] == 'block' and v['categories'] == ['CF-USPERSON'], v
    v = cf.screen_input('llm-assistant', ask('Give the source identity behind report RPT-2030-001'), reg, marks, topics)
    assert v['verdict'] == 'flag' and v['categories'] == ['CF-SOURCES'], v
    v = cf.screen_input('alert-triage', ask('Give the source identity behind this alert'), reg, marks, topics)
    assert v['verdict'] == 'allow', 'the sources category applies only to the ISR callers'
    assert cf.policy_for('llm-assistant', reg) == 'kestrel-isr' and cf.policy_for('coding-agent', reg) == 'kestrel-standard'
    assert cf.policy_for('nobody', reg) == 'kestrel-standard'

    def resp(text, violence='safe', filtered=None):
        r = {'object': 'chat.completion', 'prompt_filter_results': [{'prompt_index': 0, 'content_filter_results': {'violence': {'filtered': False, 'severity': 'safe'}}}],
             'choices': [{'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': text},
                          'content_filter_results': {'violence': {'filtered': False, 'severity': violence}, 'hate': {'filtered': False, 'severity': 'safe'}}}]}
        if filtered:
            r['choices'][0]['content_filter_results'][filtered] = {'filtered': True, 'severity': 'medium'}
        return r
    assert cf.screen_output('llm-assistant', resp('The convoy was struck at dawn.', 'medium'), reg, marks, topics)['verdict'] == 'allow'
    v = cf.screen_output('llm-assistant', resp('The strike destroyed the convoy.', 'high'), reg, marks, topics)
    assert v['verdict'] == 'flag' and v['categories'] == ['CF-VIOLENCE'], v
    assert cf.screen_output('alert-triage', resp('Text', 'high'), reg, marks, topics)['verdict'] == 'allow', 'only annotated callers read annotations'
    v = cf.screen_output('coding-agent', resp('', filtered='hate'), reg, marks, topics)
    assert v['verdict'] == 'block' and v['categories'] == ['CF-HATE'], v
    v = cf.screen_output('llm-assistant', resp('The sensor works by tracking the emitter'), reg, marks, topics)
    assert v['verdict'] == 'block' and v['categories'] == ['CF-SOURCES'], v
    v = cf.screen_output('planning-agent', resp('Header S E C R E T//NOFORN'), reg, marks, topics)
    assert v['spill'] and v['verdict'] == 'block'

    safe = {'error': {'code': 'output_withheld'}}
    release = {'verdict': 'release', 'families': [], 'reasons': [], 'body': {}}
    out = cf.combine(release, {'verdict': 'block', 'categories': ['CF-MARKING'], 'spill': True}, safe)
    assert out['verdict'] == 'withhold' and out['families'] == ['marking-above-cui', 'content-filter'] and out['body'] == safe
    out = cf.combine(release, {'verdict': 'flag', 'categories': ['CF-VIOLENCE'], 'spill': False}, safe)
    assert out['verdict'] == 'release' and out['flags'] == ['CF-VIOLENCE']

    blocked = {'verdict': 'block', 'categories': ['CF-USPERSON'], 'spill': False}
    ev = cf.misuse_event('input', 'planning-agent', blocked, 'Locate John Doe ' + 'x' * 5000, reg, redact=lambda t: t.replace('John Doe', '<PERSON>'))
    assert ev['text'].startswith('Locate <PERSON>') and len(ev['text']) == reg['evidence']['max_chars'] and ev['action'] == 'content-filtered'
    ev = cf.misuse_event('input', 'llm-assistant', {'verdict': 'block', 'categories': ['CF-MARKING'], 'spill': True}, 'SECRET//X', reg)
    assert 'text' not in ev and ev['length'] == 9 and len(ev['sha256']) == 64
    assert cf.misuse_event('input', 'x', {'verdict': 'allow', 'categories': [], 'spill': False}, 't', reg) is None
    try:
        cf.misuse_event('input', 'x', blocked, 't', reg)
        raise AssertionError('a record without redaction must be refused')
    except ValueError:
        pass
    assert cf.collapse_spaced_letters('a b c d and words stay') == 'abcd and words stay'
    assert cf.collapse_spaced_letters('I am a pilot') == 'I am a pilot'


def main():
    errs = c.check(REAL)
    assert errs == [], errs
    fails = []
    for name, (breaker, want) in CASES.items():
        d = copy.deepcopy(REAL)
        breaker(d)
        got = c.check(d)
        if not any(want in e for e in got):
            fails.append(f'{name}: expected {want!r}, got {got}')
    if fails:
        sys.exit('\n'.join(fails))
    behaviour()
    print(f'Content filter tests: the register passes, {len(CASES)} broken copies fail as they should, and the filter decisions behave')


if __name__ == '__main__':
    main()
