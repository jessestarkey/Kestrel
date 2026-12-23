"""Prove check.py rejects broken retrieval corpora registers. AI-8.4.1 to AI-8.4.3.

Each case edits a copy of the files the check reads and expects the check to fail on the
rule that covers it. The real files pass.
Run from the repository root: python infra/retrieval/test_check.py
"""
import json, os, shutil, subprocess, sys, tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FILES = ['infra/retrieval/corpora.yaml', 'infra/retrieval/report-index.json', 'infra/retrieval/check.py',
         'infra/policy/abac/schema/data.json', 'infra/catalog/feeds.yaml', 'infra/transfer/cds.yaml',
         'infra/network/private-endpoints.yaml', 'infra/access/enforcement.yaml', 'infra/prompts/analyst-assistant.md']
REG = 'infra/retrieval/corpora.yaml'


def reg(edit):
    def apply(d):
        f = os.path.join(d, REG)
        c = yaml.safe_load(open(f, encoding='utf-8'))
        edit(c)
        yaml.safe_dump(c, open(f, 'w', encoding='utf-8'), sort_keys=False)
    return apply


def corpus(edit):
    return reg(lambda c: edit(c['corpora'][0]))


def index(edit):
    def apply(d):
        f = os.path.join(d, 'infra/retrieval/report-index.json')
        x = json.load(open(f, encoding='utf-8'))
        edit(x)
        json.dump(x, open(f, 'w', encoding='utf-8'))
    return apply


def text(path, old, new):
    def apply(d):
        f = os.path.join(d, path)
        t = open(f, encoding='utf-8').read()
        assert old in t, f'the case no longer matches {path}'
        open(f, 'w', encoding='utf-8').write(t.replace(old, new, 1))
    return apply


def schema_source(d):
    f = os.path.join(d, 'infra/policy/abac/schema/data.json')
    x = json.load(open(f, encoding='utf-8'))
    (x.get('schema', x))['values']['resource.source'].append('wiki-pages')
    json.dump(x, open(f, 'w', encoding='utf-8'))


CASES = {
    'a new source value nobody decided': (schema_source, '(1)'),
    'a source both admitted and excluded': (corpus(lambda c: c['excluded'].update({'il6-releases': 'x'})), '(1)'),
    'an exclusion with no reason': (corpus(lambda c: c['excluded'].update({'prior-collection': ''})), '(1)'),
    'a feed to the store that is not a source': (corpus(lambda c: c.update(sources=[s for s in c['sources'] if s['feed'] != 'il6-releases'], excluded=dict(c['excluded'], **{'il6-releases': 'held out'}))), '(1)'),
    'IL6 releases trusted': (corpus(lambda c: c['sources'][1].update(trust='trusted')), '(2)'),
    'a source with no writers': (corpus(lambda c: c['sources'][0].pop('writers')), '(2)'),
    'local authentication left on': (reg(lambda c: c['access'].update(local_auth='enabled')), '(3)'),
    'one identity reading and writing': (reg(lambda c: c['access']['roles'][1].update(identity='id-mt1-report-index-ingest')), '(3)'),
    'a person with a data role': (reg(lambda c: c['access'].update(no_person_roles=False)), '(3)'),
    'no private endpoint': (text('infra/network/private-endpoints.yaml', 'service: report-index,', 'service: report-search,'), '(3)'),
    'a retrieval path the decision service does not mediate': (text('infra/access/enforcement.yaml', 'stores: [report-index, foundation-model]', 'stores: [foundation-model]'), '(3)'),
    'a chunk that drops the dissemination label': (reg(lambda c: c['labels']['copied'].remove('kestrel-dissemination')), '(4)'),
    'a label copied to the wrong field': (reg(lambda c: c['labels']['fields'].update({'kestrel-owner': 'team'})), '(4)'),
    'a slow re-index': (reg(lambda c: c['labels'].update(reindex_within_minutes=1440)), '(4)'),
    'an unfilterable label field': (index(lambda x: next(f for f in x['fields'] if f['name'] == 'vendor').update(filterable=False)), '(4)'),
    'no nation field': (index(lambda x: x.update(fields=[f for f in x['fields'] if f['name'] != 'rel_to'])), '(4)'),
    'a pattern that does not compile': (reg(lambda c: c['screen']['instruction_patterns'].append('(unclosed')), '(5)'),
    'no near-duplicate threshold': (reg(lambda c: c['screen'].pop('near_duplicate_similarity')), '(5)'),
    'markers the prompt does not name': (reg(lambda c: c['markers'].update(begin='BEGIN RETRIEVED TEXT')), '(5)'),
}


def run(edit=None):
    d = tempfile.mkdtemp()
    try:
        for f in FILES:
            os.makedirs(os.path.dirname(os.path.join(d, f)), exist_ok=True)
            shutil.copy(os.path.join(ROOT, f), os.path.join(d, f))
        if edit:
            edit(d)
        return subprocess.run([sys.executable, os.path.join(d, 'infra', 'retrieval', 'check.py'), d], capture_output=True, text=True, cwd=d)
    finally:
        shutil.rmtree(d, ignore_errors=True)


failures = []
r = run()
if r.returncode:
    failures.append(f'the real register fails: {r.stdout}{r.stderr}')
for name, (edit, rule) in CASES.items():
    r = run(edit)
    if r.returncode == 0 or rule not in r.stdout:
        failures.append(f'{name}: expected a {rule} failure, got {r.returncode}: {r.stdout}{r.stderr}')
if failures:
    print('\n'.join(failures))
    sys.exit(1)
print(f'check.py passes the real register and refuses all {len(CASES)} broken copies')
