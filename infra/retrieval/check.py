"""Check the retrieval corpora register against the catalog, the attribute schema, the
index definition, and the analyst assistant's prompt. AI-8.4.1 to AI-8.4.3, under AISP
Section 10.

The rules:
  (1) Every kestrel-source value the attribute schema admits is either a corpus source or
      excluded with a reason, never both, and every feed that writes to the corpus's
      store is a source, so a new source cannot reach the index undecided.
  (2) Every source is trusted or untrusted, and a source that arrives over a high-to-low
      cross domain flow is untrusted, since KESTREL did not write it.
  (3) The search service has local authentication and public access disabled, it sits
      behind a private endpoint, one identity writes, one reads, no person holds a data
      role, and the decision service mediates the retrieval path.
  (4) Every required label and the provenance and source labels are copied onto each
      chunk, each to the attribute the schema maps it to, and every label field, the
      derived control and nation fields, the screen state, the trust, and the digest are
      filterable in the index definition. A label change re-indexes within the hour.
  (5) Every screen pattern compiles, the screen thresholds are set, and the markers are
      the ones the analyst assistant's prompt names.

A root argument points the check at a copy of the repository, for the tests.
Run from the repository root: python infra/retrieval/check.py [root]
"""
import json, os, re, sys

import yaml

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = lambda *a: os.path.join(ROOT, *a)  # noqa: E731
load = lambda *a: yaml.safe_load(open(p(*a), encoding='utf-8'))  # noqa: E731
reg = load('infra', 'retrieval', 'corpora.yaml')
schema = json.load(open(p('infra', 'policy', 'abac', 'schema', 'data.json'), encoding='utf-8'))
schema = schema.get('schema', schema)
feeds = load('infra', 'catalog', 'feeds.yaml')['feeds']
cds = load('infra', 'transfer', 'cds.yaml')
errors = []

down = {cds['requests']['directions']['high-to-low']['flow']}

for c in reg['corpora']:
    cid = c['id']
    sources = {s['source']: s for s in c.get('sources') or []}
    excluded = c.get('excluded') or {}
    # (1)
    values = set(schema['values']['resource.source'])
    for v in sorted(values - set(sources) - set(excluded)):
        errors.append(f'(1) {cid}: the source {v} is neither admitted nor excluded')
    for v in sorted(set(sources) & set(excluded)):
        errors.append(f'(1) {cid}: {v} is both admitted and excluded')
    for v in sorted((set(sources) | set(excluded)) - values):
        errors.append(f'(1) {cid}: {v} is not a source value the schema admits')
    for v, why in excluded.items():
        if not why:
            errors.append(f'(1) {cid}: {v} is excluded without a reason')
    writing = {f['id']: f for f in feeds if c['reads_from'] in (f.get('stores') or [])}
    for fid in sorted(set(writing) - {s.get('feed') for s in sources.values()}):
        errors.append(f'(1) {cid}: the feed {fid} writes to {c["reads_from"]} but is not a corpus source')
    # (2)
    for v, s in sources.items():
        if s.get('trust') not in ('trusted', 'untrusted') or not s.get('writers'):
            errors.append(f'(2) {cid}: {v} needs a trust of trusted or untrusted and its writers')
        elif (writing.get(s.get('feed')) or {}).get('flow') in down and s['trust'] != 'untrusted':
            errors.append(f'(2) {cid}: {v} arrives over a high-to-low cross domain flow, so it is untrusted')

# (3)
a = reg.get('access') or {}
roles = a.get('roles') or []
if a.get('local_auth') != 'disabled' or a.get('public_network') != 'disabled' or a.get('no_person_roles') is not True:
    errors.append('(3) local authentication and public access are disabled, and no person holds a data role')
if sorted(r.get('role') for r in roles) != ['Search Index Data Contributor', 'Search Index Data Reader'] or len({r.get('identity') for r in roles}) != 2:
    errors.append('(3) exactly one identity writes the index and a different one reads it')
pe = load('infra', 'network', 'private-endpoints.yaml')['endpoints']
enf = load('infra', 'access', 'enforcement.yaml')
paths = enf['paths']
for c in reg['corpora']:
    if not any(e.get('service') == c['index'] and c['service'] in str(e.get('fqdn', '')) for e in pe):
        errors.append(f'(3) {c["id"]}: {c["service"]} has no private endpoint for {c["index"]}')
    if not any(c['index'] in (x.get('stores') or []) and x.get('kind') == 'pdp-call' for x in paths):
        errors.append(f'(3) {c["id"]}: no retrieval path asks the decision service for {c["index"]}')

# (4)
lab = reg.get('labels') or {}
need = set(schema['required_labels']) | {'kestrel-provenance', 'kestrel-source'}
if not need <= set(lab.get('copied') or []):
    errors.append(f'(4) the chunks do not copy {sorted(need - set(lab.get("copied") or []))}')
for k in lab.get('copied') or []:
    if (lab.get('fields') or {}).get(k) != schema['label_keys'].get(k):
        errors.append(f'(4) {k} is copied to {(lab.get("fields") or {}).get(k)}, not the {schema["label_keys"].get(k)} attribute the schema maps it to')
if not 0 < (lab.get('reindex_within_minutes') or 0) <= 60:
    errors.append('(4) a label change re-indexes its chunks within the hour')
for c in reg['corpora']:
    idx = json.load(open(p(*c['definition'].split('/')), encoding='utf-8'))
    filterable = {f['name'] for f in idx['fields'] if f.get('filterable')}
    want = set((lab.get('fields') or {}).values()) | {'control', 'rel_to', 'screen', 'trust', 'content_sha256', 'report_id'}
    for f in sorted(want - filterable):
        errors.append(f'(4) {c["id"]}: the index field {f} is missing or not filterable')

# (5)
s = reg.get('screen') or {}
for key in ('instruction_patterns', 'authority_patterns'):
    if not s.get(key):
        errors.append(f'(5) the screen lists no {key}')
    for pat in s.get(key) or []:
        try:
            re.compile(pat)
        except re.error as e:
            errors.append(f'(5) {pat} does not compile: {e}')
if not (s.get('encoded_run_chars', 0) >= 40 and 0 < s.get('max_term_share', 0) < 0.5 and 0.5 <= s.get('near_duplicate_similarity', 0) < 1
        and s.get('near_duplicate_reports', 0) >= 2 and s.get('chunk_chars', 0) > 0 and s.get('quarantine')):
    errors.append('(5) the screen thresholds or the quarantine are not set')
m = reg.get('markers') or {}
prompt = open(p(*m.get('prompt', 'x').split('/')), encoding='utf-8').read() if m.get('prompt') and os.path.exists(p(*m['prompt'].split('/'))) else ''
if not m.get('begin') or m['begin'] not in prompt or not m.get('end') or m['end'] not in prompt:
    errors.append('(5) the prompt markers are not the ones the analyst assistant prompt names')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
c = reg['corpora']
print(f"Retrieval: {len(c)} corpus, {sum(len(x['sources']) for x in c)} sources classified by writer, "
      f"{sum(len(x['excluded']) for x in c)} held out, labels on every chunk, and the screen before the index")
