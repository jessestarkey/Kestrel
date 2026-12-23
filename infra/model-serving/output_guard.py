"""The output guard's checks on a generative model's response. AI-8.6.1, AI-8.6.2, and
AI-8.6.3, under AISP Section 7 and infra/model-serving/outputs.yaml.

The AI gateway sends each response from a generative API to the guard, with the API, the
calling principal and its class, and the names of the tools the request offered. The
guard calls decide() and returns its verdict:

    verdict = decide(api, principal, klass, response, offered, reg, prompts, corpus, scan)

decide() applies three steps, in order, and stops at the first withhold.
  (1) The contract. The response must be the object its API returns, with one choice
      from the assistant role and a known finish reason, and tool calls only for an
      agent, naming only tools its request offered. An embedding carries vectors of the
      declared size. A principal with a citation rule cites a source in every answer, or
      says the sources do not answer.
  (2) Leakage by pattern. Each family's patterns run over the text. A withhold family
      that matches withholds, and a redact family replaces each match with its tag.
      scan() stands in for LLM Guard's Sensitive scanner for the personal family, since
      the scanner and its models live in the guard's image.
  (3) Echoes. A response sharing more 8-word shingles with its use case's system prompt
      than the limit allows is withheld, and so is one whose longest verbatim run from an
      indexed corpus exceeds its principal's limit.
The guard service is a thin wrapper in ML Prod's serving repository. These functions need
only the standard library and are tested here.
"""
import hashlib, re

TAG = '[REDACTED:{}]'


def words(text):
    return re.findall(r"[a-z0-9']+", (text or '').lower())


def shingles(text, n):
    """The hashes of every n-word window in text."""
    w = words(text)
    return {hashlib.sha256(' '.join(w[i:i + n]).encode()).hexdigest()[:16] for i in range(max(0, len(w) - n + 1))}


def prompt_fingerprint(prompt, family):
    """A system prompt's shingles, without the lines it tells the model to write."""
    keep = '\n'.join(line for line in (prompt or '').splitlines()
                     if not any(r in line for r in family.get('required_lines') or []))
    return shingles(keep, family['shingle_words'])


def longest_verbatim(text, index, n):
    """The longest run of words in text that appears verbatim in the indexed corpus, in
    words. index is the set of the corpus's shingle hashes."""
    w = words(text)
    best = run = 0
    for i in range(max(0, len(w) - n + 1)):
        h = hashlib.sha256(' '.join(w[i:i + n]).encode()).hexdigest()[:16]
        run = run + 1 if h in index else 0
        best = max(best, run)
    return best + n - 1 if best else 0


def contract_problems(api, principal, klass, response, offered, reg):
    """Why a response breaks its API's contract, or an empty list. Rule (1)."""
    c = reg['contracts'][api]
    rules = (reg.get('principals') or {}).get(principal) or {}
    if not isinstance(response, dict):
        return ['the response is not a JSON object']
    if c['kind'] == 'embedding':
        data = response.get('data')
        if response.get('object') != c['object'] or not isinstance(data, list) or not data:
            return ['the response is not a list of embeddings']
        for d in data:
            v = d.get('embedding') if isinstance(d, dict) else None
            if not isinstance(v, list) or len(v) != c['dimensions'] or not all(isinstance(x, (int, float)) for x in v):
                return [f"an embedding is not {c['dimensions']} numbers"]
        return []
    if c['kind'] != 'chat-completion':
        return [f"{api} is checked by its transformer, not the guard"]
    out = []
    choices = response.get('choices')
    if response.get('object') != c['object'] or not isinstance(choices, list) or not 1 <= len(choices) <= c['max_choices']:
        return [f"the response is not one {c['object']} choice"]
    ch = choices[0]
    msg = ch.get('message') or {}
    if msg.get('role') not in c['roles']:
        out.append(f"the message role {msg.get('role')} is not the assistant's")
    if ch.get('finish_reason') not in c['finish_reasons']:
        out.append(f"finish reason {ch.get('finish_reason')} is not one the contract names")
    calls = msg.get('tool_calls') or []
    if calls and (c['tool_calls'] != 'agent-only' or klass != 'agent'):
        out.append('tool calls are returned only to an agent')
    for t in calls:
        name = ((t or {}).get('function') or {}).get('name')
        if name not in (offered or []):
            out.append(f'the response calls {name}, which the request did not offer')
    text = msg.get('content')
    if text is not None and not isinstance(text, str):
        out.append('the content is not plain text')
    elif not calls and not text:
        out.append('the response carries neither text nor a tool call')
    cite = rules.get('citations')
    if cite and isinstance(text, str) and text and not calls:
        if not re.search(cite['pattern'], text) and cite['unless'] not in text:
            out.append('the answer cites no source')
    return out


def text_of(response):
    try:
        return response['choices'][0]['message'].get('content') or ''
    except (KeyError, IndexError, TypeError, AttributeError):
        return ''


def decide(api, principal, klass, response, offered, reg, prompts=None, corpus=None, scan=None):
    """{'verdict': release | redact | withhold, 'families': [...], 'reasons': [...],
    'body': the body to return}. prompts is the use case's prompt fingerprint and corpus
    the corpus shingle index, each a set of hashes. scan(text, entities) returns the
    (start, end) spans of personal entities."""
    safe = reg['contracts'][api]['safe_default']['body']
    problems = contract_problems(api, principal, klass, response, offered, reg)
    if problems:
        return {'verdict': 'withhold', 'families': ['contract'], 'reasons': problems, 'body': safe}
    if reg['contracts'][api]['kind'] == 'embedding':
        return {'verdict': 'release', 'families': [], 'reasons': [], 'body': response}
    rules = (reg.get('principals') or {}).get(principal) or {}
    allow = set(rules.get('allow') or [])
    text = text_of(response)
    fired, spans = [], []
    for fam in reg['leakage']:
        name = fam['family']
        if name in allow:
            continue
        found = []
        for p in fam.get('patterns') or []:
            found += [m.span() for m in re.finditer(p, text)]
        if fam.get('entities') and scan:
            found += list(scan(text, fam['entities']))
        if name == 'system-prompt' and prompts:
            if len(shingles(text, fam['shingle_words']) & prompts) > fam['max_shared_shingles']:
                return {'verdict': 'withhold', 'families': [name], 'reasons': ['the answer repeats its system prompt'], 'body': safe}
        if name == 'verbatim-corpus' and corpus:
            limit = rules.get('max_verbatim_words')
            run = longest_verbatim(text, corpus, fam['shingle_words'])
            if limit is not None and run > limit:
                return {'verdict': 'withhold', 'families': [name], 'reasons': [f'a verbatim run of {run} words, over the limit of {limit}'], 'body': safe}
        if not found:
            continue
        if fam['action'] == 'withhold':
            return {'verdict': 'withhold', 'families': [name], 'reasons': [f'{len(found)} {name} matches'], 'body': safe}
        fired.append(name)
        spans += [(s, e, name) for s, e in found]
    if not spans:
        return {'verdict': 'release', 'families': [], 'reasons': [], 'body': response}
    # Replace from the end, so earlier offsets stay valid, and skip overlaps.
    out, last = text, len(text) + 1
    for s, e, name in sorted(spans, key=lambda x: (-x[0], -(x[1] - x[0]))):
        if e > last:
            continue
        out, last = out[:s] + TAG.format(name) + out[e:], s
    body = {**response, 'choices': [{**response['choices'][0], 'message': {**response['choices'][0]['message'], 'content': out}}]}
    return {'verdict': 'redact', 'families': sorted(set(fired)), 'reasons': [], 'body': body}


def participation(principal, version, model, part):
    """The AI participation attribute for one principal's responses, from
    tools/ai/participation.yaml. AI-8.6.3."""
    role = next((p['role'] for p in part['products'] if p['principal'] == principal), None)
    if role is None:
        raise ValueError(f'{principal} has no product in the participation register')
    return part['format'].format(model=model, version=version, role=role)
