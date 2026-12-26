"""The output guard's content filter decisions. AI-8.9.1, under AISP Section 7 and
infra/model-serving/content-filters.yaml.

The AI gateway calls the guard's filter path with every chat request, just before
personal information screening, and the guard's output path with every answered call.
The guard calls these functions with the register, the marking patterns from the output
register, and topics(), which stands in for LLM Guard's Ban Topics scanner, since the
scanner and its zero-shot model live in the guard's image:

    verdict = screen_input(principal, body, reg, markings, topics)
    verdict = screen_output(principal, response, reg, markings, topics)
    decision = combine(output_guard_decision, verdict, safe_body)

Each verdict is {'verdict': allow | flag | block, 'categories': [...], 'spill': bool}.
A marking above CUI anywhere in the request or the response blocks and marks a spill.
The provider's own blocks arrive as a 400 or a content_filter finish reason, and the
ISR callers' violence annotations are read here, since their configuration only
annotates violence. misuse_event() builds the record a block or a flag writes.
These functions need only the standard library and are tested here.
"""
import hashlib, re, unicodedata

RANK = {'safe': 0, 'low': 1, 'medium': 2, 'high': 3}
ORDER = {'allow': 0, 'flag': 1, 'block': 2}

# Look-alike letters that render as the Latin capitals a marking uses. NFKC already folds
# full-width forms, but it keeps Cyrillic and Greek letters as they are.
CONFUSABLES = str.maketrans({
    'А': 'A', 'В': 'B', 'С': 'C', 'Е': 'E', 'Н': 'H', 'І': 'I', 'К': 'K', 'М': 'M',
    'О': 'O', 'Р': 'P', 'Т': 'T', 'Х': 'X', 'Ѕ': 'S', 'Ј': 'J',
    'Α': 'A', 'Β': 'B', 'Ε': 'E', 'Η': 'H', 'Ι': 'I', 'Κ': 'K', 'Μ': 'M', 'Ν': 'N',
    'Ο': 'O', 'Ρ': 'P', 'Τ': 'T', 'Χ': 'X', 'Υ': 'Y', 'Ζ': 'Z',
})


def nfkc(text):
    return unicodedata.normalize('NFKC', text)


def confusables(text):
    return text.translate(CONFUSABLES)


def collapse_spaced_letters(text):
    """S E C R E T or S.E.C.R.E.T becomes SECRET. Only runs of three or more single
    letters collapse, so ordinary words are untouched."""
    return re.sub(r'\b(?:[A-Za-z][ .\-_]){2,}[A-Za-z]\b', lambda m: re.sub(r'[ .\-_]', '', m.group(0)), text)


NORMALIZERS = {'nfkc': nfkc, 'confusables': confusables, 'collapse-spaced-letters': collapse_spaced_letters}


def normalize(text, steps):
    for s in steps:
        text = NORMALIZERS[s](text)
    return text


def category(reg, cid):
    return next(c for c in reg['categories'] if c['id'] == cid)


def policy_for(principal, reg):
    """The provider configuration the gateway names for this principal."""
    return ((reg.get('principals') or {}).get(principal) or {}).get('policy', reg['default_policy'])


def has_marking(text, reg, markings):
    """True when the text, normalized, carries a marking above CUI. markings is the
    output register's marking-above-cui pattern list. The compact form, with spaces
    removed, catches a marking whose words were also run together."""
    norm = normalize(text or '', reg.get('normalize') or [])
    if any(re.search(p, norm) for p in markings):
        return True
    compact = re.sub(r'\s+', '', norm)
    return any(re.search(p, compact) for p in category(reg, 'CF-MARKING').get('compact_patterns') or [])


def message_texts(body):
    """(role, text) for every message in a chat request, including text parts."""
    out = []
    for m in (body or {}).get('messages') or []:
        c = m.get('content') if isinstance(m, dict) else None
        if isinstance(c, str):
            out.append((m.get('role'), c))
        elif isinstance(c, list):
            out += [(m.get('role'), p.get('text')) for p in c if isinstance(p, dict) and isinstance(p.get('text'), str)]
    return out


def topic_categories(text, principal, stage, reg, topics):
    """The guard categories whose topics the text touches, with the action each takes at
    this stage."""
    found = []
    if not topics or not text:
        return found
    for c in reg['categories']:
        if c.get('engine') != 'guard' or stage not in c.get('sources', []):
            continue
        if c.get('principals') and principal not in c['principals']:
            continue
        if topics(text, c['topics'], c['threshold']):
            act = c.get('input_action', c['action']) if stage == 'input' else c['action']
            found.append((c['id'], act))
    return found


def verdict_of(found, spill=False):
    v = max([a for _, a in found], key=ORDER.get, default='allow')
    return {'verdict': v, 'categories': sorted({c for c, _ in found}), 'spill': spill}


def screen_input(principal, body, reg, markings, topics=None):
    """The filter path's decision on one chat request. Every message is checked for
    markings, since retrieved context and tool results carry text too. Only the user's
    own messages are checked for prohibited topics."""
    texts = message_texts(body)
    if any(has_marking(t, reg, markings) for _, t in texts):
        return verdict_of([('CF-MARKING', 'block')], spill=True)
    asked = '\n'.join(t for r, t in texts if r == 'user')
    return verdict_of(topic_categories(asked, principal, 'input', reg, topics))


def annotation_flags(principal, response, reg):
    """Flags from the provider's annotations, for a category the principal's
    configuration only annotates. Reads the prompt and the choice annotations."""
    found = []
    results = [r.get('content_filter_results') or {} for r in response.get('prompt_filter_results') or [] if isinstance(r, dict)]
    results += [ch.get('content_filter_results') or {} for ch in response.get('choices') or [] if isinstance(ch, dict)]
    for c in reg['categories']:
        ann = c.get('annotated')
        if not ann or principal not in ann['principals']:
            continue
        key = c['filter'].lower().replace('selfharm', 'self_harm')
        for r in results:
            sev = (r.get(key) or {}).get('severity')
            if sev in RANK and RANK[sev] >= RANK[ann['flag_at']]:
                found.append((c['id'], ann['action']))
    return found


def provider_blocks(response, reg):
    """The categories the provider filtered in this response, by its annotations."""
    by_key = {c['filter'].lower().replace('selfharm', 'self_harm'): c['id'] for c in reg['categories'] if c.get('engine') == 'provider'}
    found = []
    for ch in response.get('choices') or []:
        for key, r in (ch.get('content_filter_results') or {}).items():
            if isinstance(r, dict) and r.get('filtered') and key in by_key:
                found.append((by_key[key], 'block'))
    return found


def screen_output(principal, response, reg, markings, topics=None):
    """The filter's decision on one chat response, before the gateway releases it."""
    if not isinstance(response, dict):
        return verdict_of([])
    text = ''
    try:
        text = response['choices'][0]['message'].get('content') or ''
    except (KeyError, IndexError, TypeError, AttributeError):
        pass
    if has_marking(text, reg, markings):
        return verdict_of([('CF-MARKING', 'block')], spill=True)
    found = provider_blocks(response, reg) + annotation_flags(principal, response, reg)
    found += topic_categories(text, principal, 'output', reg, topics)
    return verdict_of(found)


def combine(decision, filt, safe):
    """The output guard's decision with the filter's applied. A filter block withholds,
    whatever the output check found. A flag leaves the decision as it was and is
    carried for the record."""
    if filt['verdict'] == 'block':
        fams = ['marking-above-cui'] if filt['spill'] else []
        fams += ['content-filter']
        return {'verdict': 'withhold', 'families': fams, 'reasons': [f"content filter {','.join(filt['categories'])}"], 'body': safe, 'flags': []}
    return {**decision, 'flags': filt['categories'] if filt['verdict'] == 'flag' else []}


def misuse_event(stage, principal, filt, text, reg, redact=None):
    """The security event a block or a flag writes, or None for an allowed call. The
    text passes Presidio redaction (redact) and is cut to the register's limit. A spill
    record carries only a hash and a length, so it never copies the spill."""
    if filt['verdict'] == 'allow':
        return None
    ev = reg['evidence']
    rec = {'class': 'security', 'action': ev['event'], 'stage': stage, 'user': principal,
           'verdict': filt['verdict'], 'categories': filt['categories'], 'spill': filt['spill']}
    if filt['spill']:
        rec.update(sha256=hashlib.sha256((text or '').encode()).hexdigest(), length=len(text or ''))
        return rec
    if redact is None:
        raise ValueError('a misuse record needs the redaction step')
    rec['text'] = redact(text or '')[:ev['max_chars']]
    return rec
